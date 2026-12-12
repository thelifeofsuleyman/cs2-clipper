"""Clip catalog — the source of truth for the dashboard and montage builder.

Each saved clip becomes one record persisted to ``clips.json``. We store the
file path (clips stay where OBS wrote them) plus metadata the engine knows at
capture time (kills, map, round, side) and user edits (title, tags, favorite),
and per-target upload status. JSON keeps it dependency-free and easy to inspect;
a single lock guards concurrent access from the engine thread and web requests.
"""
from __future__ import annotations

import json
import math
import shutil
import threading
from uuid import uuid4
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any

from . import paths
from .log import log


class ClipBudgetFull(OSError):
    def __init__(self):
        super().__init__("The clip storage budget is full. Free space in Recently deleted or increase the budget.")


class HighlightNotKept(ValueError):
    """The saved streak is below the configured per-match cutoff."""


def collection_names(values) -> list[str]:
    if (not isinstance(values, list) or len(values) > 30
            or any(not isinstance(value, str) or not 1 <= len(value.strip()) <= 60
                   or any(ord(char) < 32 for char in value) for value in values)):
        raise ValueError("Choose up to 30 collection names of 1 to 60 characters.")
    return list(dict.fromkeys(value.strip() for value in values))


@dataclass
class Clip:
    id: str
    path: str
    created: float          # epoch seconds (caller stamps it)
    kills: int = 1
    map_name: str = "unknown"
    round_n: int = 0
    side: str = "?"
    title: str = ""
    tags: list[str] = field(default_factory=list)
    favorite: bool = False
    size_mb: float = 0.0
    duration: float = 0.0
    has_audio: bool | None = None
    thumb: str = ""                       # thumbnail filename under thumbs_dir
    uploads: dict[str, str] = field(default_factory=dict)  # target -> "ok"|"error: .."
    match_id: str = ""
    match_mode: str = ""
    match_started: float = 0.0
    kill_markers: list[dict] = field(default_factory=list)
    deleted: bool = False
    collections: list[str] = field(default_factory=list)
    ranked_highlight: bool = False

    def exists(self) -> bool:
        return Path(self.path).is_file()


class Catalog:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._revision = 0
        self._clips: dict[str, Clip] = {}
        self._unreadable_records: list[Any] = []
        self._needs_catalog_backup = False
        self._load()

    def _load(self) -> None:
        f = paths.catalog_file()
        if not f.exists():
            return
        try:
            raw = json.loads(f.read_bytes())
            if not isinstance(raw, list):
                raise ValueError("expected a list of clips")
        except (OSError, ValueError) as exc:
            self._needs_catalog_backup = True
            log(f"clips.json unreadable ({exc}); the original will be backed up before saving.")
            return
        for record in raw:
            try:
                clip = Clip(**record)
                if (not isinstance(clip.id, str) or not isinstance(clip.path, str)
                        or type(clip.created) not in (int, float) or not math.isfinite(clip.created)):
                    raise ValueError("invalid clip ID, path, or timestamp")
                self._clips[clip.id] = clip
            except (TypeError, ValueError, OverflowError):
                self._unreadable_records.append(record)
        if self._unreadable_records:
            log(f"Skipped {len(self._unreadable_records)} unreadable clip records. Their data was kept.")

    @property
    def revision(self) -> int:
        with self._lock:
            return self._revision

    def _save_locked(self) -> None:
        file = paths.catalog_file()
        if self._needs_catalog_backup and file.exists():
            backup = file.with_name(f"{file.stem}.unreadable-{uuid4().hex}.json")
            try:
                shutil.copyfile(file, backup)
            except OSError:
                try:
                    backup.unlink(missing_ok=True)
                except OSError:
                    pass
                raise
            self._needs_catalog_backup = False
            log(f"Preserved the unreadable catalog as {backup.name}.")
        data = [asdict(c) for c in self._clips.values()] + self._unreadable_records
        paths.atomic_write_text(file, json.dumps(data, indent=2))
        self._needs_catalog_backup = False
        self._revision += 1

    def add(self, clip: Clip, budget: int = 0) -> None:
        with self._lock:
            if budget:
                incoming = Path(clip.path)
                size = incoming.stat().st_size
                if size > budget:
                    raise ClipBudgetFull()
                other_paths = {Path(c.path) for c in self._clips.values() if c.id != clip.id}
                other_paths.discard(incoming)
                remaining = budget - size
                if self._sum_file_sizes(other_paths, stop_at=remaining + 1) > remaining:
                    raise ClipBudgetFull()
            previous = self._clips.get(clip.id)
            self._clips[clip.id] = clip
            try:
                self._save_locked()
            except OSError:
                if previous is None:
                    del self._clips[clip.id]
                else:
                    self._clips[clip.id] = previous
                raise

    def get(self, clip_id: str, *, include_deleted: bool = False) -> Clip | None:
        with self._lock:
            clip = self._clips.get(clip_id)
            return clip if clip and (include_deleted or not clip.deleted) else None

    def restore(self, records: list[Clip], budget: int = 0) -> None:
        """Apply a backup in a single catalog write, keeping local paths that still work."""
        with self._lock:
            previous = self._clips
            current_bytes = self._used_bytes_locked() if budget else 0
            updated = previous.copy()
            for record in records:
                local = previous.get(record.id)
                if local:
                    still_exists = local.exists()
                    record = replace(record, path=local.path if still_exists else record.path,
                                     thumb=local.thumb, uploads=local.uploads, deleted=local.deleted,
                                     ranked_highlight=still_exists and local.ranked_highlight)
                updated[record.id] = record
            self._clips = updated
            try:
                if budget:
                    limit = max(budget, current_bytes)
                    if self._used_bytes_locked(stop_at=limit + 1) > limit:
                        raise ClipBudgetFull()
                self._save_locked()
            except OSError:
                self._clips = previous
                raise

    def _match_candidates(self, match_id: str) -> list[Clip]:
        return [clip for clip in self._clips.values() if clip.match_id == match_id
                and clip.ranked_highlight and not (clip.favorite or clip.deleted or clip.collections)]

    def would_keep_highlight(self, match_id: str, kills: int, limit: int) -> bool:
        with self._lock:
            candidates = self._match_candidates(match_id)
            return len(candidates) < limit or kills > sorted((c.kills for c in candidates), reverse=True)[limit - 1]

    def add_ranked(self, clip: Clip, limit: int, budget: int = 0) -> None:
        with self._lock:
            candidates = [*self._match_candidates(clip.match_id), clip]
            kept = sorted(candidates, key=lambda c: (-c.kills, c.created, c.id))[:limit]
            if clip not in kept:
                raise HighlightNotKept()
            retired = [candidate for candidate in candidates if candidate not in kept]
            retired_ids = {removed.id for removed in retired}
            previous = self._clips
            self._clips = {key: value for key, value in previous.items() if key not in retired_ids}
            self._clips[clip.id] = replace(clip, ranked_highlight=True)
            try:
                if budget and self._used_bytes_locked(stop_at=budget + 1) > budget:
                    raise ClipBudgetFull()
                self._save_locked()
            except OSError:
                self._clips = previous
                raise
            live_files = {Path(c.path) for c in self._clips.values()}
            for old in retired:
                old_path = Path(old.path)
                try:
                    if old_path not in live_files:
                        old_path.unlink(missing_ok=True)
                    if old.thumb:
                        (paths.thumbs_dir() / Path(old.thumb).name).unlink(missing_ok=True)
                except OSError as exc:
                    log(f"Could not remove a replaced highlight: {exc}")

    def update(self, clip_id: str, **fields: Any) -> Clip | None:
        with self._lock:
            c = self._clips.get(clip_id)
            if c is None or c.deleted:
                return None
            updated = replace(c, **{key: value for key, value in fields.items() if key in Clip.__dataclass_fields__})
            if updated == c:
                return c
            self._clips[clip_id] = updated
            try:
                self._save_locked()
            except OSError:
                self._clips[clip_id] = c
                raise
            return updated

    def set_upload_status(self, clip_id: str, target: str, status: str) -> None:
        with self._lock:
            c = self._clips.get(clip_id)
            if c is None or c.uploads.get(target) == status:
                return
            self._clips[clip_id] = replace(c, uploads={**c.uploads, target: status})
            try:
                self._save_locked()
            except OSError:
                self._clips[clip_id] = c
                raise

    @staticmethod
    def _sum_file_sizes(files: Iterable[Path], *, stop_at: int | None = None) -> int:
        total = 0
        for path in files:
            try:
                total += path.stat().st_size
            except FileNotFoundError:
                continue
            if stop_at is not None and total >= stop_at:
                break
        return total

    def _used_bytes_locked(self, *, stop_at: int | None = None) -> int:
        return self._sum_file_sizes({Path(clip.path) for clip in self._clips.values()}, stop_at=stop_at)

    def used_bytes(self, *, stop_at: int | None = None) -> int:
        """Count stored bytes, optionally stopping once the requested threshold is reached."""
        # Snapshot paths under the lock to keep slow drive reads from blocking edits.
        with self._lock:
            files = {Path(clip.path) for clip in self._clips.values()}
        return self._sum_file_sizes(files, stop_at=stop_at)

    def set_deleted(self, clip_id: str, deleted: bool) -> bool:
        with self._lock:
            clip = self._clips.get(clip_id)
            if not clip or clip.deleted == deleted:
                return False
            if deleted and clip.favorite:
                raise ValueError("Remove this clip from Favorites before deleting it.")
            self._clips[clip_id] = replace(clip, deleted=deleted)
            try:
                self._save_locked()
            except OSError:
                self._clips[clip_id] = clip
                raise
            return True

    def remove(self, clip_id: str, delete_file: bool = False, *, from_trash: bool = False) -> bool:
        with self._lock:
            clip = self._clips.get(clip_id)
            if not clip or clip.deleted != from_trash:
                return False
            if clip.favorite:
                raise ValueError("Remove this clip from Favorites before deleting it.")
            path = Path(clip.path)
            shared = any(c.id != clip_id and Path(c.path) == path for c in self._clips.values())
            del self._clips[clip_id]
            try:
                self._save_locked()
            except OSError:
                self._clips[clip_id] = clip
                raise
            if delete_file and not shared:
                try:
                    path.unlink(missing_ok=True)
                except OSError:
                    self._clips[clip_id] = clip
                    try:
                        self._save_locked()
                    except OSError as exc:
                        log(f"Could not restore the clip entry after deletion failed: {exc}")
                    raise
        if delete_file:
            if clip.thumb:
                try:
                    (paths.thumbs_dir() / Path(clip.thumb).name).unlink(missing_ok=True)
                except OSError as exc:
                    log(f"Could not remove the clip thumbnail: {exc}")
        return True

    def relink(self, old_folder: Path, new_folder: Path) -> int:
        with self._lock:
            original = self._clips
            updated = original.copy()
            occupied = {Path(c.path).resolve() for c in original.values() if c.exists()}
            count = 0
            for clip in original.values():
                source = Path(clip.path)
                if clip.exists() or not source.is_absolute():
                    continue
                source = source.resolve()
                if not source.is_relative_to(old_folder):
                    continue
                target = (new_folder / source.relative_to(old_folder)).resolve()
                if (not target.is_relative_to(new_folder) or target in occupied
                        or target.suffix.lower() not in {".mp4", ".mkv", ".mov"} or not target.is_file()):
                    continue
                updated[clip.id] = replace(clip, path=str(target), ranked_highlight=False)
                occupied.add(target)
                count += 1
            if count:
                self._clips = updated
                try:
                    self._save_locked()
                except OSError:
                    self._clips = original
                    raise
            return count

    def list(self, *, deleted: bool = False) -> list[Clip]:
        """Newest first."""
        with self._lock:
            return sorted((c for c in self._clips.values() if c.deleted == deleted),
                          key=lambda c: c.created, reverse=True)
