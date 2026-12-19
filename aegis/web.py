"""Flask app: GSI endpoint + dashboard + setup wizard + JSON API.

One server on the GSI port does double duty. CS2 POSTs ticks to ``/`` (method
POST); a browser hitting ``/`` (method GET) gets the dashboard — so the existing
GSI .cfg needs no change. Everything the web UI needs is a small JSON API under
``/api`` plus media-streaming routes for clip playback and thumbnails.

The HTML pages live in ``pages.py`` as self-contained strings (inline CSS/JS) so
there are no template/static files to locate after PyInstaller freezes the app.
"""
from __future__ import annotations

import re
import secrets
import sys
import tempfile
import threading
import time
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from stat import S_ISREG

from flask import Flask, Response, abort, g, jsonify, redirect, request, send_file

from . import __version__, audio, config, library_backup, media, paths, update
from .batch_exports import BatchExports, LIMITS_MB, MAX_CLIPS
from .config import Config
from .clips import Catalog, ClipBudgetFull, collection_names
from .engine import Engine, format_caption
from .log import log, recent
from .pages import DASHBOARD_HTML, SETUP_HTML

_VIDEO_MIME = {".mp4": "video/mp4", ".mkv": "video/x-matroska", ".mov": "video/quicktime"}


def create_app(cfg: Config, catalog: Catalog, engine: Engine) -> Flask:
    app = Flask(__name__)
    app.config.update(MAX_CONTENT_LENGTH=256 * 1024, AEGIS_SESSION=secrets.token_hex(32))
    session = app.config["AEGIS_SESSION"]
    media_job = threading.Lock()
    clip_edit = threading.Lock()
    release_checker = update.ReleaseChecker(cfg)
    exports = BatchExports(cfg, catalog, engine.can_batch_export, clip_edit)

    @app.before_request
    def check_local_request():
        if not re.fullmatch(r"(?:localhost|127\.0\.0\.1)(?::[0-9]{1,5})?", request.host, re.I):
            abort(400)
        origin = request.headers.get("Origin")
        if origin is not None and origin != request.host_url.rstrip("/"):
            abort(403)
        if request.headers.get("Sec-Fetch-Site") in {"cross-site", "same-site"}:
            abort(403)
        if request.path.startswith("/api/"):
            if not secrets.compare_digest(request.headers.get("X-Aegis-Session", "").encode(), session.encode()):
                abort(403)

    @app.after_request
    def protect_response(response):
        response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.path.startswith("/api/") or response.mimetype == "text/html":
            response.headers["Cache-Control"] = "no-store"
        if nonce := g.get("csp_nonce"):
            response.headers["Content-Security-Policy"] = (
                f"default-src 'self'; script-src 'nonce-{nonce}'; style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data:; media-src 'self' blob:; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
            )
        return response

    def render_page(page: str) -> str:
        g.csp_nonce = secrets.token_hex(24)
        return page.replace("<script>", f'<script nonce="{g.csp_nonce}">').replace("%SESSION%", session)

    def run_media_job(run, lock=media_job):
        if not lock.acquire(blocking=False):
            return jsonify(ok=False, error="Another video operation is still running."), 409
        try:
            return run()
        except ClipBudgetFull as exc:
            return jsonify(ok=False, error=str(exc)), 409
        except Exception as e:
            log(f"Video operation failed: {e}")
            return jsonify(ok=False, error="Video operation failed. See Activity for details."), 500
        finally:
            lock.release()

    def persist_settings(patch):
        try:
            cfg.update(patch, persist=True)
        except OSError as exc:
            if paths.disk_full(exc):
                return jsonify(error="The settings drive is full. Free some space and try again."), 507
            return jsonify(error="Could not save settings. Check that the settings drive is writable."), 503
        return None

    # ───────── GSI ingest (CS2 POSTs here) ─────────
    @app.post("/")
    def gsi_in():
        try:
            engine.handle_payload(request.get_json(silent=True) or {})
        except Exception as e:
            log(f"handle_payload error: {e}")
        return "", 200

    @app.get("/health")
    def health():
        return jsonify(ok=True, **engine.status())

    # ───────── pages ─────────
    @app.get("/")
    def dashboard():
        if cfg.get("first_run"):
            return redirect("/setup")
        return render_page(DASHBOARD_HTML.replace("%VER%", __version__).replace("%MAX_EXPORT_CLIPS%", str(MAX_CLIPS))
                           .replace("%AUTO_UPDATE%", "true" if cfg.get("update.auto_check") else "false"))

    @app.get("/setup")
    def setup():
        first_run = bool(cfg.get("first_run"))
        return render_page(SETUP_HTML.replace("%VER%", __version__)
                           .replace("%FIRST_RUN%", "true" if first_run else "false")
                           .replace("%SETUP_INTRO_HIDDEN%", "" if first_run else "hidden")
                           .replace("%SETTINGS_INTRO_HIDDEN%", "hidden" if first_run else ""))

    # ───────── status / logs ─────────
    @app.get("/api/status")
    def api_status():
        return jsonify(engine.status())

    @app.get("/api/diagnostics")
    def api_diagnostics():
        status = engine.status()
        recorder_status = status["recorder"]
        cs2_dir = _find_gsi_dir(cfg)
        gsi_installed = bool(cs2_dir and _gsi_is_current(cs2_dir, int(cfg.get("engine.gsi_port"))))
        game_running = _cs2_running()
        return jsonify(
            version=__version__,
            capture={key: recorder_status[key] for key in
                     ("backend", "state", "encoder", "method", "fps", "audio", "audio_source")
                     if key in recorder_status},
            buffer_ready=status["replay_available"],
            game_updates_connected=status["gsi_connected"],
            automatic_highlights=status.get("automatic_highlights"),
            cs2_running=game_running,
            connection_file_installed=gsi_installed,
            checks=_diagnostic_checks(status, game_running, gsi_installed, bool(cs2_dir)),
            prioritize_game_fps=cfg.game_fps_priority(),
            this_session=engine.replay_metrics(),
        )

    @app.get("/api/audio-status")
    def api_audio_status():
        status = engine.recorder.status()
        return jsonify(source=status.get("audio_source", "off"), level=status.get("audio_level", 0),
                       warning=status.get("audio_warning", ""), state=status.get("audio", "off"))

    @app.post("/api/audio-preview")
    def api_audio_preview():
        body = request.get_json(silent=True)
        source = body.get("source") if isinstance(body, dict) else None
        if source not in ("cs2", "desktop") or (source == "desktop" and cfg.window_capture()):
            return jsonify(error="Choose an allowed recording audio source."), 400

        def preview():
            with tempfile.TemporaryDirectory(prefix="roundlatch-audio-") as scratch:
                wav = Path(scratch) / "preview.wav"
                try:
                    audio.capture_preview(source, wav)
                except (ValueError, OSError) as exc:
                    return jsonify(error=str(exc)), 422
                return send_file(BytesIO(wav.read_bytes()), mimetype="audio/wav")

        return run_media_job(preview, clip_edit)

    @app.get("/api/app-health")
    def api_app_health():
        enabled = engine.health.enabled
        downloads = release_checker.cached_downloads()
        error = ""
        retry_at = None
        if request.args.get("downloads") == "1":
            result = release_checker.check(manual=True)
            error, retry_at = result.error, result.retry_at
            downloads = result.downloads
            if downloads is None and error:
                downloads = release_checker.cached_downloads()
                if downloads is not None:
                    error += " Showing the last download count RoundLatch retrieved."
        counts = engine.health.snapshot()
        if enabled and downloads is not None:
            counts["latest_release_downloads"] = downloads
        return jsonify(enabled=enabled, counts=counts, latest_release_downloads=downloads,
                       download_error=error, retry_at=retry_at)

    @app.post("/api/quit")
    def api_quit():
        """Fully exit the app (stop the engine + process). Used by the close
        dialog's 'Quit' choice; 'Run in background' just closes the window."""
        import os
        import threading

        def _bye():
            try:
                engine.stop_recording()
            except Exception:
                pass
            os._exit(0)
        threading.Timer(0.5, _bye).start()   # let the HTTP response return first
        return jsonify(ok=True)

    @app.get("/api/logs")
    def api_logs():
        return jsonify(lines=recent(200))

    # ───────── clips ─────────
    @lru_cache(maxsize=1)
    def library_snapshot(catalog_revision: int, file_check_period: int) -> tuple[str, str]:
        # The cache key forces a fresh file check after catalog edits or every 30 seconds.
        clips = app.json.dumps([_clip_json(c) for c in catalog.list()], separators=(",", ":"))
        # Keep the revision stable if that check finds the same library.
        revision = sha256(clips.encode("utf-8")).hexdigest()
        return revision, clips

    @app.get("/api/clips")
    def api_clips():
        if "since" not in request.args:
            return jsonify(clips=[_clip_json(c) for c in catalog.list()])
        revision, clips = library_snapshot(catalog.revision, int(time.monotonic() // 30))
        if request.args["since"] == revision:
            return jsonify(unchanged=True)
        return app.response_class(f'{{"revision":"{revision}","clips":{clips}}}', mimetype="application/json")

    @app.post("/api/clips/<clip_id>")
    def api_update_clip(clip_id: str):
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify(error="Provide clip changes as a JSON object."), 400
        if "title" in body and (not isinstance(body["title"], str) or len(body["title"]) > 240):
            return jsonify(error="Clip titles can be up to 240 characters."), 400
        if "favorite" in body and not isinstance(body["favorite"], bool):
            return jsonify(error="Favorite must be true or false."), 400
        if "tags" in body and (not isinstance(body["tags"], list)
                               or not all(isinstance(tag, str) for tag in body["tags"])):
            return jsonify(error="Tags must be a list of text labels."), 400
        allowed = {k: body[k] for k in ("title", "tags", "favorite") if k in body}
        if "collections" in body:
            try:
                allowed["collections"] = collection_names(body["collections"])
            except ValueError as exc:
                return jsonify(error=str(exc)), 400
        try:
            c = catalog.update(clip_id, **allowed)
        except OSError as exc:
            if paths.disk_full(exc):
                return jsonify(error="The clip library drive is full. Free some space and try again."), 507
            return jsonify(error="Could not save the clip edit. Check that the library drive is available and writable."), 503
        return (jsonify(_clip_json(c)) if c else (jsonify(error="not found"), 404))

    @app.delete("/api/clips/<clip_id>")
    def api_delete_clip(clip_id: str):
        # Delete the actual video file too, by default (pass ?keep=1 to keep it).
        delete_file = request.args.get("keep") != "1"
        try:
            ok = catalog.remove(clip_id, delete_file=delete_file)
        except ValueError as exc:
            return jsonify(error=str(exc)), 409
        except OSError:
            return jsonify(error="Could not delete the clip. Check that its drive is available."), 503
        return (jsonify(ok=True) if ok else (jsonify(error="not found"), 404))

    @app.get("/api/deleted-clips")
    def api_deleted_clips():
        clips = []
        sizes = {}
        deleted = catalog.list(deleted=True)
        active_paths = {Path(clip.path) for clip in catalog.list()}
        deleted_counts = Counter(Path(clip.path) for clip in deleted)
        for clip in deleted:
            path = Path(clip.path)
            data = _clip_json(clip)
            data["shared_file"] = path in active_paths or deleted_counts[path] > 1
            clips.append(data)
            if data["size_bytes"] is not None:
                sizes[path] = data["size_bytes"]
        reclaimable = sum(size for path, size in sizes.items() if path not in active_paths)
        return jsonify(clips=clips, total_bytes=sum(sizes.values()), reclaimable_bytes=reclaimable)

    @app.post("/api/deleted-clips/<clip_id>")
    def api_change_deleted_clip(clip_id: str):
        body = request.get_json(silent=True)
        action = body.get("action") if isinstance(body, dict) else None
        if action not in ("trash", "restore", "delete"):
            return jsonify(error="Choose a supported clip action."), 400
        try:
            ok = (catalog.remove(clip_id, delete_file=True, from_trash=True) if action == "delete"
                  else catalog.set_deleted(clip_id, action == "trash"))
        except ValueError as exc:
            return jsonify(error=str(exc)), 409
        except OSError:
            return jsonify(error="Could not update the clip. Check that its drive is available."), 503
        return jsonify(ok=True) if ok else (jsonify(error="Clip not found in this view."), 404)

    @app.get("/api/clip-storage")
    def api_clip_storage():
        try:
            return jsonify(used_bytes=catalog.used_bytes(), budget_bytes=cfg.clip_budget_bytes())
        except OSError:
            return jsonify(error="One of the clip locations is unavailable."), 503

    @app.post("/api/clip-storage/relink")
    def api_relink_clips():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify(error="Enter the original and moved clip folders."), 400
        old, new = body.get("old"), body.get("new")
        if any(not isinstance(folder, str) or not folder or folder.startswith(("\\\\?\\", "\\\\.\\"))
               or not Path(folder).is_absolute() for folder in (old, new)):
            return jsonify(error="Enter two absolute folder paths."), 400
        try:
            old_path, new_path = Path(old).resolve(), Path(new).resolve(strict=True)
            if not new_path.is_dir() or old_path == new_path:
                return jsonify(error="Choose a different, available folder for the moved clips."), 400
            count = catalog.relink(old_path, new_path)
        except (OSError, ValueError, RuntimeError):
            return jsonify(error="Could not reconnect clips. Check the folder paths and try again."), 400
        return jsonify(ok=True, count=count)

    @app.post("/api/library-backup")
    def api_library_backup():
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or body.get("action") not in ("create", "restore"):
            return jsonify(error="Choose to create or restore a library backup."), 400
        try:
            archive = library_backup.backup_path(body.get("path"))
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        create = body["action"] == "create"
        include_videos = body.get("videos", False)
        folder = body.get("folder", "")
        if type(include_videos) is not bool or not isinstance(folder, str):
            return jsonify(error="Check the video option and folder path."), 400

        def handle():
            try:
                if create:
                    result = library_backup.create_backup(catalog, archive, include_videos)
                else:
                    target = paths.clips_dir(folder.strip()) if folder.strip() else engine.clips_dir()
                    result = library_backup.restore_backup(catalog, archive, target, cfg.clip_budget_bytes())
            except FileExistsError:
                return jsonify(error="That backup already exists. Choose another name."), 409
            except ValueError as exc:
                return jsonify(error=str(exc)), 400
            except ClipBudgetFull:
                raise
            except OSError:
                return jsonify(error="Could not access the backup or clip folder. Check its path and free space."), 503
            return jsonify(ok=True, **result)

        return run_media_job(handle, clip_edit)

    @app.post("/api/clips/<clip_id>/share")
    def api_share_clip(clip_id: str):
        c = catalog.get(clip_id)
        if not c or not c.exists():
            return jsonify(error="clip file missing"), 404
        caption = c.title or format_caption(c.kills, c.map_name, c.round_n, c.side)
        return jsonify(results=engine.fan_out(c, caption))

    @app.post("/api/clips/<clip_id>/export")
    def api_export_clip(clip_id: str):
        c = catalog.get(clip_id)
        source = Path(c.path) if c else None
        if source is None or source.suffix.lower() not in _VIDEO_MIME or not source.is_file():
            return jsonify(error="Clip file missing."), 404
        body = request.get_json(silent=True)
        limit = body.get("max_mb") if isinstance(body, dict) else None
        if type(limit) is not int or limit not in LIMITS_MB:
            return jsonify(error="Choose a 10 MB or 25 MB size limit."), 400
        try:
            window = _export_window(body)
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        max_bytes = limit * 1_000_000

        def export():
            if window is None and source.stat().st_size <= max_bytes:
                with source.open("rb") as clip:
                    data = clip.read(max_bytes + 1)
                if 0 < len(data) <= max_bytes:
                    response = send_file(BytesIO(data), download_name=source.name,
                                         as_attachment=True, mimetype=_VIDEO_MIME[source.suffix.lower()])
                    response.headers["X-Aegis-Original"] = "1"
                    return response
            if not engine.can_batch_export():
                return jsonify(error="This copy needs encoding. Queue it to protect gameplay.",
                               queue_required=True), 409
            ffmpeg = media.resolve_ffmpeg(cfg.get("ffmpeg_path", ""))
            if not ffmpeg:
                return jsonify(error="FFmpeg is unavailable. You can download the original instead."), 503
            with tempfile.TemporaryDirectory(prefix="aegis-share-") as scratch:
                out = Path(scratch) / "share.mp4"
                options = {"window": window} if window is not None else {}
                try:
                    ready = media.reencode_to_fit(ffmpeg, source, out, max_bytes,
                                                  pause=lambda: not engine.can_batch_export(), **options)
                except media.ExportPaused:
                    return jsonify(error="CS2 started while the copy was encoding. Queue it for later.",
                                   queue_required=True), 409
                if not ready:
                    return jsonify(error="Could not fit this clip under the selected limit. Try a larger limit."), 422
                data = out.read_bytes()
            return send_file(BytesIO(data), download_name=f"{source.stem}-share.mp4",
                             as_attachment=True, mimetype="video/mp4")

        return run_media_job(export, clip_edit)

    @app.get("/api/batch-exports")
    def api_batch_exports():
        since = request.args.get("since")
        revision, jobs = exports.snapshot(since)
        if since is None:
            return jsonify(jobs=jobs)
        zip_available = engine.can_batch_export()
        if jobs is None:
            return jsonify(unchanged=True, zip_available=zip_available)
        return jsonify(revision=revision, jobs=jobs, zip_available=zip_available)

    @app.post("/api/batch-exports")
    def api_queue_exports():
        body = request.get_json(silent=True)
        clip_ids = body.get("clip_ids") if isinstance(body, dict) else None
        limit = body.get("max_mb") if isinstance(body, dict) else None
        if (not isinstance(clip_ids, list) or not 1 <= len(clip_ids) <= MAX_CLIPS
                or any(not isinstance(clip_id, str) or len(clip_id) > 128 for clip_id in clip_ids)):
            return jsonify(error=f"Choose up to {MAX_CLIPS} match clips."), 400
        if type(limit) is not int or limit not in LIMITS_MB:
            return jsonify(error="Choose a 10 MB or 25 MB limit per clip."), 400
        try:
            job = exports.add(list(dict.fromkeys(clip_ids)), limit, window=_export_window(body))
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        except OSError:
            return jsonify(error="Could not write to the export folder."), 503
        return jsonify(job=job), 202

    @app.delete("/api/batch-exports/<job_id>")
    def api_remove_batch(job_id: str):
        try:
            if exports.remove(job_id):
                return jsonify(ok=True)
        except ValueError as exc:
            return jsonify(error=str(exc)), 409
        except OSError:
            return jsonify(error="Could not remove the local export copies."), 503
        return jsonify(error="Batch not found."), 404

    @app.get("/exports/<job_id>/<int:index>")
    def download_batch_clip(job_id: str, index: int):
        found = exports.download(job_id, index)
        if not found:
            return "not found", 404
        source, name = found
        try:
            return send_file(source, download_name=name, as_attachment=True,
                             mimetype=_VIDEO_MIME[source.suffix], conditional=True)
        except FileNotFoundError:
            return "not found", 404
        except OSError:
            return "The export file is unavailable.", 503

    @app.get("/exports/<job_id>/zip")
    def download_batch_zip(job_id: str):
        def package():
            try:
                archive = exports.bundle(job_id)
            except media.ExportPaused:
                return jsonify(error="Download the batch ZIP during a break in CS2."), 409
            except OSError:
                return jsonify(error="Could not package these exports. Check free disk space."), 503
            if not archive:
                return "Export batch is unavailable.", 404
            try:
                size = archive.seek(0, 2)
                archive.seek(0)
                response = send_file(archive, download_name="RoundLatch-exports.zip",
                                     as_attachment=True, mimetype="application/zip")
            except BaseException:
                archive.close()
                raise
            response.content_length = size
            return response

        return run_media_job(package, clip_edit)

    @app.post("/api/clips/<clip_id>/trim")
    def api_trim_clip(clip_id: str):
        clip = catalog.get(clip_id)
        source = Path(clip.path) if clip else None
        if source is None or source.suffix.lower() not in _VIDEO_MIME or not source.is_file():
            return jsonify(error="Clip file missing."), 404
        body = request.get_json(silent=True)
        start = body.get("start") if isinstance(body, dict) else None
        end = body.get("end") if isinstance(body, dict) else None
        if (type(start) not in (float, int) or type(end) not in (float, int)
                or not 0 <= start < end < float("inf") or end - start < 0.249):
            return jsonify(error="Choose at least 0.25 seconds within the clip."), 400

        def save_copy():
            try:
                trimmed = engine.trim_clip(clip, start, end)
            except ValueError as exc:
                return jsonify(error=str(exc)), 400
            if not trimmed:
                return jsonify(error="Could not trim the clip. See Activity for details."), 422
            return jsonify(ok=True, clip=_clip_json(trimmed)), 201

        return run_media_job(save_copy, clip_edit)

    # ───────── media streaming (range-enabled for seeking) ─────────
    @app.get("/clip/<clip_id>/video")
    @app.get("/clip/<clip_id>/download")
    def clip_video(clip_id: str):
        c = catalog.get(clip_id)
        if not c:
            return "not found", 404
        path = Path(c.path)
        mime = _VIDEO_MIME.get(path.suffix.lower())
        try:
            if not mime or not path.is_file():
                return "not found", 404
            return send_file(path, conditional=True, mimetype=mime,
                             as_attachment=request.path.endswith("/download"))
        except FileNotFoundError:
            return "not found", 404
        except OSError:
            return "The clip drive is unavailable.", 503

    @app.get("/clip/<clip_id>/thumb")
    def clip_thumb(clip_id: str):
        c = catalog.get(clip_id)
        if c and c.thumb:
            try:
                root = paths.thumbs_dir().resolve()
                tp = (root / c.thumb).resolve()
                if tp.parent == root and tp.suffix.lower() == ".jpg" and tp.is_file():
                    response = send_file(tp, conditional=True, mimetype="image/jpeg")
                    response.headers["Cache-Control"] = "private, max-age=300"
                    return response
            except (OSError, RuntimeError):
                pass
        return _placeholder_thumb()

    # ───────── montage ─────────
    @app.post("/api/merge-round")
    def api_merge_round():
        body = request.get_json(silent=True)
        ids = body.get("clip_ids") if isinstance(body, dict) else None
        if (not isinstance(ids, list) or not 2 <= len(ids) <= MAX_CLIPS
                or any(not isinstance(item, str) or len(item) > 128 for item in ids)
                or len(set(ids)) != len(ids)):
            return jsonify(error=f"Choose 2 to {MAX_CLIPS} different clips."), 400
        if not engine.can_batch_export():
            return jsonify(error="Merge clips after the match or with CS2 closed."), 409

        def merge():
            try:
                clip = engine.merge_round_clips(ids)
            except ValueError as exc:
                return jsonify(error=str(exc)), 400
            return jsonify(ok=True, clip=_clip_json(clip)) if clip else (
                jsonify(error="Could not merge these clips. See Activity."), 422)

        return run_media_job(merge, clip_edit)

    @app.post("/api/montage")
    def api_montage():
        body = request.get_json(silent=True)
        ids = body.get("clip_ids") if isinstance(body, dict) else None
        limit = int(cfg.get("montage.max_clips", 12))
        if not isinstance(ids, list) or not 1 <= len(ids) <= limit or not all(isinstance(i, str) for i in ids):
            return jsonify(error=f"Select between 1 and {limit} available clips."), 400

        def build():
            out = engine.build_montage(ids)
            if out is None:
                return jsonify(error="Could not build the montage. Check your clips and the Activity log."), 400
            return jsonify(ok=True, file=out.name)

        return run_media_job(build)

    @app.get("/api/montages")
    def api_montages():
        items = sorted(paths.montages_dir().glob("*.mp4"),
                       key=lambda p: p.stat().st_mtime, reverse=True)
        return jsonify(montages=[m.name for m in items])

    @app.get("/montage/<name>")
    def montage_video(name: str):
        root = paths.montages_dir().resolve()
        p = (root / name).resolve()
        if p.parent != root or p.suffix.lower() != ".mp4" or not p.is_file():
            return "not found", 404
        return send_file(p, conditional=True, mimetype="video/mp4")

    # ───────── setup wizard API ─────────
    @app.get("/api/config")
    def api_get_config():
        return jsonify({**cfg.as_dict(), "default_clips_dir": str(paths.data_root() / "clips")})

    @app.post("/api/config")
    def api_set_config():
        patch = request.get_json(silent=True)
        if not _valid_settings_patch(patch):
            return jsonify(error="Provide settings as a JSON object with settings groups."), 400
        if patch.get("engine", {}).get("highlight_modes", "all") not in ("off", "all", "no_deathmatch", "competitive"):
            return jsonify(error="Choose a supported automatic highlight mode."), 400
        highlights = patch.get("engine", {})
        for mode in ("premier", "competitive", "deathmatch"):
            limit = highlights.get(f"{mode}_clip_limit", -1)
            if type(limit) is not int or not -1 <= limit <= 20:
                return jsonify(error="Use -1 for the default, 0 to turn a mode off, or a limit from 1 to 20."), 400
        if highlights.get("highlight_window", "standard") not in ("standard", "competitive", "custom"):
            return jsonify(error="Choose a supported highlight timing preset."), 400
        for key in ("highlight_before", "highlight_after"):
            if key in highlights and (type(highlights[key]) not in (int, float) or not 0.5 <= highlights[key] <= 10):
                return jsonify(error="Choose 0.5 to 10 seconds around each kill."), 400
        if patch.get("recording", {}).get("audio_source", "off") not in ("off", "desktop", "cs2"):
            return jsonify(error="Choose a supported recording audio source."), 400
        if type(patch.get("recording", {}).get("window_only", False)) is not bool:
            return jsonify(error="Choose whether to capture only the CS2 window."), 400
        if "replay" in patch.get("hotkeys", {}):
            from .hotkeys import parse_hotkey

            shortcut = patch["hotkeys"]["replay"]
            if not isinstance(shortcut, str):
                return jsonify(error="Enter a valid replay shortcut."), 400
            if shortcut:
                try:
                    parse_hotkey(shortcut)
                except ValueError as exc:
                    return jsonify(error=str(exc)), 400
        if "clips_dir" in patch.get("storage", {}):
            folder = patch["storage"]["clips_dir"]
            if not isinstance(folder, str):
                return jsonify(error="Choose a folder path."), 400
            folder = folder.strip()
            patch["storage"]["clips_dir"] = folder
            if folder:
                try:
                    with tempfile.TemporaryFile(dir=paths.clips_dir(folder)):
                        pass
                except (OSError, ValueError):
                    return jsonify(error="Choose an absolute folder path that RoundLatch can write to."), 400
        if "budget_gib" in patch.get("storage", {}):
            budget = patch["storage"]["budget_gib"]
            if type(budget) is not int or not 0 <= budget <= 4096:
                return jsonify(error="Choose a whole-number storage budget between 0 and 4096 GiB."), 400
        before = cfg.as_dict()
        if error := persist_settings(patch):
            return error
        if "metrics" in patch:
            engine.health.flush()
        recording = cfg.get("recording")
        backend_changed = before["recording"] != recording
        if recording["backend"] == "obs":
            backend_changed = backend_changed or before["obs"] != cfg.get("obs")
        if cfg.get("verify_first_replay") and (backend_changed or before["hotkeys"] != cfg.get("hotkeys")):
            engine.replay_receipt = None
        # Editing sharing or highlight settings should not clear the replay buffer.
        if backend_changed and not cfg.get("first_run"):
            engine.restart_recording()
        return jsonify(ok=True, config=cfg.as_dict())

    @app.get("/api/detect")
    def api_detect():
        from . import media
        cs2 = _find_gsi_dir(cfg)
        ffmpeg = media.resolve_ffmpeg(cfg.get("ffmpeg_path", ""))
        # Report the running encoder, if any. Spawning FFmpeg to list compiled
        # encoders can hang first-run detection on a cold Windows launch.
        encoder = ""
        if cfg.get("recording.backend") == "builtin":
            status = engine.recorder.status()
            if status.get("capturing"):
                encoder = status.get("encoder", "")
        return jsonify(
            cs2_cfg_dir=str(cs2) if cs2 else "",
            gsi_installed=bool(cs2 and _gsi_is_current(cs2, int(cfg.get("engine.gsi_port")))),
            ffmpeg=ffmpeg or "",
            encoder=encoder,
            gpu_accel=bool(encoder and encoder != "libx264"),
            obs_replay_dir=str(config.detect_obs_replay_dir() or ""),
        )

    @app.post("/api/install-gsi")
    def api_install_gsi():
        """Copy the GSI .cfg into CS2's cfg folder so detection 'just works'."""
        body = request.get_json(silent=True)
        target_dir = body.get("cs2_cfg_dir", "") if isinstance(body, dict) else ""
        if not isinstance(target_dir, str):
            return jsonify(error="Enter a CS2 cfg folder path."), 400
        dest_dir = Path(target_dir) if target_dir else _find_gsi_dir(cfg)
        if not dest_dir or not dest_dir.is_dir():
            return jsonify(error="CS2 cfg folder not found — set it manually"), 400
        try:
            written, changed = install_gsi(cfg, dest_dir)
        except Exception as e:
            return jsonify(error=str(e)), 500
        if target_dir and str(dest_dir) != cfg.get("engine.cs2_cfg_dir"):
            if error := persist_settings({"engine": {"cs2_cfg_dir": str(dest_dir)}}):
                return error
        return jsonify(ok=True, path=str(written), restart_required=changed)

    @app.post("/api/test-clip")
    def api_test_clip():
        return run_media_job(lambda: jsonify(engine.trigger_test_clip()))

    @app.post("/api/capture-test")
    def api_capture_test():
        if cfg.window_capture():
            return jsonify(ok=False, error="Focus CS2 and use your replay shortcut to test window capture."), 409
        return run_media_job(lambda: jsonify(engine.trigger_capture_test()))

    @app.post("/api/replay")
    def api_save_replay():
        def save():
            result = engine.save_replay()
            if result["ok"]:
                clip = catalog.get(result["clip_id"])
                if clip:
                    result["clip"] = _clip_json(clip)
            return jsonify(result)

        return run_media_job(save)

    @app.post("/api/finish-setup")
    def api_finish_setup():
        if not cfg.get("first_run"):
            return jsonify(ok=True)
        dest = _find_gsi_dir(cfg)
        if not dest:
            return jsonify(error="Connect CS2 first. Choose its game\\csgo\\cfg folder in Settings if it was not found."), 409
        if not _gsi_is_current(dest, int(cfg.get("engine.gsi_port"))):
            return jsonify(error="Connect CS2 in Settings before starting RoundLatch."), 409
        if error := persist_settings({"first_run": False, "verify_first_replay": True}):
            return error
        engine.restart_recording()  # begin capturing now that setup is done
        return jsonify(ok=True)

    @app.post("/api/verify-replay")
    def api_verify_replay():
        body = request.get_json(silent=True)
        action = body.get("action") if isinstance(body, dict) else None
        if action not in ("start", "dismiss", "confirm"):
            return jsonify(error="Choose how to continue the replay check."), 400
        if action == "confirm":
            receipt = engine.replay_receipt or {}
            clip_id = receipt.get("clip_id")
            clip = catalog.get(clip_id) if clip_id and clip_id == body.get("clip_id") else None
            if not clip or not clip.exists():
                return jsonify(error="Save another replay with your shortcut and play it back first."), 409
        if error := persist_settings({"verify_first_replay": action == "start"}):
            return error
        if action == "start":
            engine.replay_receipt = None
        return jsonify(ok=True)

    # ───────── auto-update ─────────
    @app.get("/api/update/check")
    def api_update_check():
        result = release_checker.check(manual=request.args.get("manual") == "1")
        return jsonify(update=result.info.as_dict() if result.info else None,
                       current=_version(), error=result.error, retry_at=result.retry_at)

    @app.post("/api/update/apply")
    def api_update_apply():
        result = release_checker.check()
        if result.error:
            return jsonify(ok=False, error=result.error, retry_at=result.retry_at), 503
        if not result.info:
            return jsonify(ok=False, detail="You're on the latest version."), 400
        return jsonify(update.start_apply(result.info))

    @app.get("/api/update/progress")
    def api_update_progress():
        from . import update
        return jsonify(update.get_progress())

    return app


# ───────── helpers ─────────
def _export_window(body: dict) -> tuple[float, float] | None:
    if "start" not in body and "end" not in body:
        return None
    start, end = body.get("start"), body.get("end")
    if (type(start) not in (int, float) or type(end) not in (int, float)
            or not 0 <= start < end < float("inf") or end - start < 0.249):
        raise ValueError("Choose at least 0.25 seconds within the clip.")
    return start, end


_UI_SETTINGS = {
    "storage": {"clips_dir", "budget_gib"},
    "metrics": {"enabled": bool},
    "hotkeys": {"replay"},
    "engine": {"debounce_sec", "min_kills", "highlight_modes", "cs2_cfg_dir",
               "highlight_window", "highlight_before", "highlight_after",
               "premier_clip_limit", "competitive_clip_limit", "deathmatch_clip_limit"},
    "recording": {"backend", "preset", "prioritize_game_fps", "speaker_audio", "audio_source", "compact_video",
                  "clip_seconds", "only_when_game_running", "window_only"},
    "polish": {"enabled"},
    "obs": {"replay_dir", "port", "password"},
    "uploads": {
        "automatic": bool,
        "telegram": {"enabled", "bot_token", "chat_id"},
        "discord": {"enabled", "webhook_url"},
        "youtube": {"enabled", "client_secrets", "privacy"},
    },
}


def _valid_settings_patch(patch, allowed=_UI_SETTINGS):
    if allowed is bool:
        return type(patch) is bool
    if not isinstance(patch, dict) or any(key not in allowed for key in patch):
        return False
    if isinstance(allowed, set):
        return all(type(value) in (str, int, float, bool) for value in patch.values())
    return all(_valid_settings_patch(value, allowed[key]) for key, value in patch.items())


def _version() -> str:
    return __version__


def _clip_json(c) -> dict:
    path = Path(c.path)
    try:
        stats = path.stat()
        size = stats.st_size if S_ISREG(stats.st_mode) else None
    except OSError:
        size = None
    return {
        "id": c.id, "title": c.title, "kills": c.kills, "map": c.map_name,
        "round": c.round_n, "side": c.side, "tags": c.tags, "favorite": c.favorite,
        "has_thumbnail": bool(c.thumb), "size_mb": c.size_mb, "duration": c.duration, "has_audio": c.has_audio, "created": c.created,
        "size_bytes": size, "uploads": c.uploads, "missing": size is None,
        "match_id": c.match_id, "match_mode": c.match_mode, "match_started": c.match_started,
        "kill_markers": c.kill_markers,
        "collections": c.collections,
    }


_GSI_FILENAME = "gamestate_integration_aegis_clipper.cfg"


def _cs2_running() -> bool:
    if sys.platform != "win32":
        return False
    try:
        from .winprocess import is_running
        return is_running("cs2.exe")
    except OSError:
        return False


def _diagnostic_checks(status: dict, game_running: bool, gsi_installed: bool,
                       game_found: bool) -> list[dict[str, str]]:
    """Turn local recorder signals into concise, non-sensitive next steps."""
    checks = []

    def issue(code: str, title: str, detail: str, action: str, href: str) -> None:
        checks.append(dict(code=code, title=title, detail=detail, action=action, href=href))

    if not gsi_installed and not status.get("gsi_connected"):
        detail = ("RoundLatch found CS2, but its game update file is missing or out of date. "
                  "Repair the connection, then restart CS2 if it is open." if game_found else
                  "RoundLatch could not find the CS2 folder. Select its cfg folder in Connection settings.")
        issue("connection_file", "Automatic highlights are not connected", detail,
              "Repair connection" if game_found else "Find CS2 folder", "/setup#connection")
    elif game_running and not status.get("gsi_connected"):
        issue("game_updates", "CS2 is not sending game updates",
              "Manual replays can still work, but automatic kills need game updates. Close CS2 completely and launch it again. If this stays disconnected, repair the connection in Settings.",
              "Connection settings", "/setup#connection")

    rec = status.get("recorder") or {}
    if rec.get("backend") == "obs":
        if rec.get("obs_connected") is False:
            issue("obs_connection", "OBS is disconnected",
                  "Open OBS and check its WebSocket connection in Recording settings.",
                  "Recording settings", "/setup#recording")
        elif not rec.get("capturing"):
            issue("obs_buffer", "OBS Replay Buffer is off",
                  "Start the Replay Buffer in OBS so RoundLatch can save clips.",
                  "Recording settings", "/setup#recording")
    elif rec.get("state") == "error":
        if "ffmpeg" in str(rec.get("detail") or "").lower():
            issue("ffmpeg", "Video tools are unavailable",
                  "Reinstall with the Windows installer, then run Test recording.",
                  "Test recording", "/setup#capture-test")
        else:
            issue("capture", "Recording could not start",
                  "Run Test recording for a specific error, then review the recorder log below.",
                  "Test recording", "/setup#capture-test")
    elif (game_running and rec.get("backend") == "builtin" and
          rec.get("state") not in ("starting", "paused_window") and
          not status.get("replay_available")):
        issue("buffer", "Replay buffer is not ready",
              "Open Recording settings and run Test recording. Check the recorder log below if it fails.",
              "Test recording", "/setup#capture-test")

    save_error = str(rec.get("save_error") or "").lower()
    if "warming up" in save_error:
        issue("buffer_warming", "Replay buffer is still starting",
              "Wait a few seconds for the buffer to fill, then try Save replay again.",
              "Test recording", "/setup#capture-test")
    elif "ffmpeg" in save_error:
        if not any(check["code"] == "ffmpeg" for check in checks):
            issue("ffmpeg", "Video tools are unavailable",
                  "Reinstall with the Windows installer, then run Test recording.",
                  "Test recording", "/setup#capture-test")
    elif "full" in save_error:
        issue("storage_full", "The recording drive is full",
              "Free space on the clip or replay buffer drive, or choose another clip folder.",
              "Storage settings", "/setup#storage")
    elif save_error and rec.get("backend") == "obs":
        if rec.get("obs_connected") is not False and rec.get("capturing"):
            issue("obs_save", "OBS did not save the last replay",
                  "Check the OBS replay folder and available space, then try Save replay again.",
                  "Recording settings", "/setup#recording")
    elif save_error:
        issue("save", "The last replay could not be saved",
              "Review the recorder log below, then run Test recording to find the cause.",
              "Test recording", "/setup#capture-test")
    if rec.get("audio_source") not in (None, "off") and rec.get("audio") == "unavailable":
        issue("audio", "Recording audio is unavailable",
              "Check the selected audio source and run the audio preview in Recording settings.",
              "Recording settings", "/setup#recording")
    elif rec.get("audio_warning") and "default playback device" in rec["audio_warning"].lower():
        issue("audio_device", "Playback device changed",
              "Select your current audio source and run the audio preview in Recording settings.",
              "Recording settings", "/setup#recording")
    elif (game_running and status.get("gsi_connected") and rec.get("audio_warning") and
          "no audio detected" in rec["audio_warning"].lower()):
        issue("audio_signal", "No recording audio detected",
              "If CS2 is playing sound, check the audio meter and preview in Recording settings.",
              "Recording settings", "/setup#recording")

    storage = status.get("storage") or {}
    if any((storage.get(name) or {}).get("available") is False for name in ("clips", "buffer")):
        issue("storage_folder", "A recording folder is unavailable",
              "Check the clip folder and replay buffer location in Storage settings.",
              "Storage settings", "/setup#storage")
    elif "full" not in save_error and any((storage.get(name) or {}).get("low") for name in ("clips", "buffer")):
        issue("storage_space", "Recording space is low",
              "Free space on the recording drive or choose another clip folder.",
              "Storage settings", "/setup#storage")
    return checks


def _find_gsi_dir(cfg: Config) -> Path | None:
    stored = cfg.get("engine.cs2_cfg_dir", "")
    if stored and Path(stored).is_dir():
        return Path(stored)
    return config.detect_cs2_cfg_dir()


def _gsi_is_current(directory: Path, port: int) -> bool:
    try:
        text = (directory / _GSI_FILENAME).read_text(encoding="utf-8")
        return f'"http://127.0.0.1:{port}"' in text
    except (OSError, UnicodeError):
        return False


def install_gsi(cfg: Config, directory: Path) -> tuple[Path, bool]:
    port = int(cfg.get("engine.gsi_port"))
    if _gsi_is_current(directory, port):
        return directory / _GSI_FILENAME, False
    src = Path(__file__).resolve().parent.parent / "cfg" / _GSI_FILENAME
    written = _write_gsi_cfg(src, directory, port)
    log(f"Installed CS2 integration to {written}")
    return written, True


def _write_gsi_cfg(src: Path, dest_dir: Path, port: int) -> Path:
    """Copy the template cfg, rewriting its uri to the configured GSI port."""
    dest = dest_dir / _GSI_FILENAME
    if src.exists():
        text = src.read_text(encoding="utf-8")
    else:
        text = _DEFAULT_GSI_CFG
    import re
    text = re.sub(r'"uri"\s+"[^"]*"', f'"uri"           "http://127.0.0.1:{port}"', text)
    dest.write_text(text, encoding="utf-8")
    return dest


_DEFAULT_GSI_CFG = '''"Aegis Clipper Service v1"
{
    "uri"           "http://127.0.0.1:3000"
    "timeout"       "5.0"
    "buffer"        "0.1"
    "throttle"      "0.5"
    "heartbeat"     "10.0"
    "data"
    {
        "provider"            "1"
        "map"                 "1"
        "round"               "1"
        "player_id"           "1"
        "player_state"        "1"
        "player_match_stats"  "1"
    }
}
'''


# A 1x1 transparent-ish gray PNG used when a clip has no thumbnail yet.
def _placeholder_thumb() -> Response:
    import base64
    png = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    )
    return Response(png, mimetype="image/png", headers={"Cache-Control": "no-store"})
