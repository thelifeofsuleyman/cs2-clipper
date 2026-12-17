import time
from pathlib import Path
from types import SimpleNamespace

from aegis import uploaders, update
from aegis.clips import Catalog, Clip


# ───────── uploader registry / selection ─────────
def test_build_enabled_returns_only_on_targets(cfg):
    cfg.set("uploads.discord.enabled", True)
    names = [u.name for u in uploaders.build_enabled(cfg)]
    assert "gallery" in names and "discord" in names
    assert "telegram" not in names


def test_gallery_uploader_ok_for_existing_file(cfg, tmp_path):
    f = tmp_path / "clip.mp4"
    f.write_bytes(b"x")
    res = uploaders.GalleryUploader(cfg).send(f, "cap")
    assert res.ok


def test_unconfigured_targets_report_not_configured(cfg, tmp_path):
    f = tmp_path / "clip.mp4"
    f.write_bytes(b"x")
    assert not uploaders.TelegramUploader(cfg).send(f, "cap").ok
    assert not uploaders.DiscordUploader(cfg).send(f, "cap").ok
    assert not uploaders.YouTubeUploader(cfg).send(f, "cap").ok


def test_discord_uploads_a_bounded_copy_from_a_separate_folder(cfg, tmp_path, monkeypatch):
    from aegis.uploaders import discord

    source = tmp_path / "source.mp4"
    source.write_bytes(b"recording")
    cfg.set("uploads.discord.webhook_url", "https://discord.com/api/webhooks/1/test-token")
    cfg.set("uploads.discord.max_mb", 0.000007)
    copies = []

    def encode(_ffmpeg, video, out, limit):
        assert video == source and limit == 7
        assert out.parent != source.parent
        out.write_bytes(b"copy")
        copies.append(out)
        return True

    def post(_url, *, files, **kwargs):
        assert files["file"][1].read() == b"copy"
        assert kwargs["allow_redirects"] is False
        return SimpleNamespace(status_code=204)

    monkeypatch.setattr(discord.media, "reencode_to_fit", encode)
    monkeypatch.setattr(discord.requests, "post", post)
    assert uploaders.DiscordUploader(cfg).send(source, "Clip").ok
    assert not copies[0].parent.exists()
    assert source.read_bytes() == b"recording"


# ───────── update semver ─────────
def test_semver_compare():
    assert update.is_newer("v2.1.0", "2.0.0")
    assert update.is_newer("2.0.1", "2.0.0")
    assert not update.is_newer("2.0.0", "2.0.0")
    assert not update.is_newer("v1.9.9", "2.0.0")
    assert update._parse("v2.10.1") == (2, 10, 1)


def test_update_check_noop_for_placeholder_repo(cfg):
    cfg.set("update.repo", "OWNER/REPO")
    assert update.check(cfg) is None      # never touches the network


def test_update_requires_exact_installer_and_digest(cfg, monkeypatch):
    version = "v99.0.0"
    url = f"{update._RELEASES}/download/{version}/{update._INSTALLER}"
    asset = {"name": update._INSTALLER, "browser_download_url": url, "size": 2}
    payload = {"tag_name": version, "assets": [asset]}
    monkeypatch.setattr(update.requests, "get", lambda *a, **kw: SimpleNamespace(
        status_code=200, json=lambda: payload))
    assert update.check(cfg).asset_url == ""
    asset["digest"] = "sha256:" + "a" * 64
    assert update.check(cfg).asset_url == url
    asset["name"] = "other.exe"
    assert update.check(cfg).asset_url == ""


def test_update_checks_are_reused_until_github_allows_retry(cfg, monkeypatch):
    clock = [1_000.0]
    calls = []
    limited = SimpleNamespace(status_code=429, headers={"X-RateLimit-Remaining": "0",
                                                       "X-RateLimit-Reset": "1065"})
    success = SimpleNamespace(status_code=200, json=lambda: {"tag_name": "v99.0.0", "assets": []})
    monkeypatch.setattr(update, "time", SimpleNamespace(time=lambda: clock[0], monotonic=lambda: clock[0]))

    def get(*args, **kwargs):
        calls.append(True)
        return limited if len(calls) == 1 else success

    monkeypatch.setattr(update.requests, "get", get)
    checker = update.ReleaseChecker(cfg)
    first = checker.check()
    assert "temporarily limiting update and download checks" in first.error
    assert first.retry_at == 1065
    clock[0] += 31
    assert checker.check(manual=True) == first
    assert len(calls) == 1
    clock[0] = 1065
    assert checker.check(manual=True).info.version == "99.0.0"
    clock[0] += 20
    assert checker.check().info.version == "99.0.0"
    assert checker.check(manual=True).info.version == "99.0.0"
    assert len(calls) == 2
    clock[0] += 10
    assert checker.check(manual=True).info.version == "99.0.0"
    assert len(calls) == 3


# ───────── catalog ─────────
def test_catalog_add_update_remove_persist(data_dir):
    cat = Catalog()
    c = Clip(id="a1", path=str(data_dir / "a.mp4"), created=time.time(), kills=3)
    cat.add(c)
    assert cat.update("a1", title="My Ace", favorite=True).favorite
    # reload from disk -> persisted
    assert Catalog().get("a1").title == "My Ace"
    cat.update("a1", favorite=False)
    assert cat.remove("a1")
    assert Catalog().get("a1") is None


def test_catalog_list_newest_first(data_dir):
    cat = Catalog()
    cat.add(Clip(id="old", path="x", created=100.0))
    cat.add(Clip(id="new", path="x", created=200.0))
    assert [c.id for c in cat.list()] == ["new", "old"]


def test_download_count_survives_failed_refresh_without_reusing_update(cfg, monkeypatch):
    clock = [1000]
    monkeypatch.setattr(update.time, "monotonic", lambda: clock[0])
    results = iter([update.ReleaseCheck(downloads=42), update.ReleaseCheck(error="Offline"),
                    update.ReleaseCheck(downloads=0)])
    monkeypatch.setattr(update, "_fetch_release", lambda _: next(results))
    checker = update.ReleaseChecker(cfg)
    assert checker.check().downloads == 42
    clock[0] += 31
    assert checker.check(manual=True).error == "Offline"
    assert checker.cached_downloads() == 42
    clock[0] += 31
    assert checker.check(manual=True).downloads == 0
    assert checker.cached_downloads() == 0


def test_rate_limit_retry_accepts_http_date(monkeypatch):
    from email.utils import formatdate

    monkeypatch.setattr(update.time, "time", lambda: 1000)
    assert update._rate_limit_reset({"Retry-After": formatdate(1090, usegmt=True)}) == 1090
    assert update._rate_limit_reset({"Retry-After": formatdate(900, usegmt=True)}) == 1060
    assert update._rate_limit_reset({"Retry-After": "invalid"}) == 1060


def test_upload_status_revision_only_changes_after_successful_write(data_dir, monkeypatch):
    import pytest
    from aegis import paths

    catalog = Catalog()
    clip = Clip(id="clip", path=str(data_dir / "clip.mp4"), created=1)
    catalog.add(clip)
    catalog.set_upload_status("clip", "discord", "sent")
    revision = catalog.revision

    def fail(*args):
        raise OSError("disk unavailable")

    monkeypatch.setattr(paths, "atomic_write_text", fail)
    catalog.set_upload_status("clip", "discord", "sent")
    assert catalog.update("clip", favorite=False).favorite is False
    with pytest.raises(OSError, match="disk unavailable"):
        catalog.update("clip", favorite=True)
    assert catalog.get("clip").favorite is False
    with pytest.raises(OSError, match="disk unavailable"):
        catalog.set_upload_status("clip", "discord", "failed")
    assert catalog.revision == revision
    assert catalog.get("clip").uploads == Catalog().get("clip").uploads == {"discord": "sent"}


def test_permanent_delete_keeps_video_when_catalog_write_fails(data_dir, monkeypatch):
    import pytest
    from aegis import paths

    catalog = Catalog()
    video = data_dir / "clip.mp4"
    video.write_bytes(b"video")
    catalog.add(Clip(id="clip", path=str(video), created=1, deleted=True))

    def fail(*args):
        raise OSError("catalog unavailable")

    monkeypatch.setattr(paths, "atomic_write_text", fail)
    with pytest.raises(OSError, match="catalog unavailable"):
        catalog.remove("clip", delete_file=True, from_trash=True)
    assert video.read_bytes() == b"video"
    assert catalog.get("clip", include_deleted=True).deleted


def test_permanent_delete_restores_entry_when_video_is_locked(data_dir, monkeypatch):
    import pytest

    catalog = Catalog()
    video = data_dir / "clip.mp4"
    video.write_bytes(b"video")
    catalog.add(Clip(id="clip", path=str(video), created=1, deleted=True))
    unlink = Path.unlink

    def locked(path, *args, **kwargs):
        if path == video:
            raise PermissionError("video is in use")
        return unlink(path, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "unlink", locked)
        with pytest.raises(PermissionError, match="video is in use"):
            catalog.remove("clip", delete_file=True, from_trash=True)

    restarted = Catalog()
    assert restarted.get("clip", include_deleted=True).deleted
    assert video.read_bytes() == b"video"
    assert restarted.remove("clip", delete_file=True, from_trash=True)
    assert not video.exists()
    assert Catalog().get("clip", include_deleted=True) is None


def test_catalog_keeps_valid_clips_and_preserves_unreadable_rows(data_dir):
    import json
    from aegis import paths

    file = paths.catalog_file()
    broken = {"unrecognized": "data worth keeping"}
    bad_date = {"id": "bad-date", "path": str(data_dir / "bad.mp4"), "created": "yesterday"}
    file.write_text(json.dumps([
        {"id": "first", "path": str(data_dir / "first.mp4"), "created": 1},
        broken,
        bad_date,
        {"id": "last", "path": str(data_dir / "last.mp4"), "created": 2},
    ]), encoding="utf8")
    catalog = Catalog()
    assert [clip.id for clip in catalog.list()] == ["last", "first"]
    catalog.update("first", favorite=True)
    saved = json.loads(file.read_text(encoding="utf8"))
    assert broken in saved and bad_date in saved
    assert Catalog().get("first").favorite
    assert Catalog().get("last") is not None


def test_catalog_preserves_unreadable_file_before_first_save(data_dir):
    from aegis import paths

    original = b"[incomplete catalog"
    file = paths.catalog_file()
    file.write_bytes(original)
    catalog = Catalog()
    assert catalog.list() == []
    assert file.read_bytes() == original
    catalog.add(Clip(id="new", path=str(data_dir / "new.mp4"), created=1))
    catalog.update("new", favorite=True)
    backups = list(file.parent.glob("clips.unreadable-*.json"))
    assert len(backups) == 1 and backups[0].read_bytes() == original
    assert Catalog().get("new").favorite
