"""Regression tests for logical bugs found in the audit."""
import json
import time
from pathlib import Path

from aegis import config, paths, recorder
from aegis.clips import Catalog
from aegis.engine import Engine


# ── atomic JSON writes survive being read back (no truncation) ──
def test_atomic_write_replaces_cleanly(data_dir):
    target = data_dir / "x.json"
    paths.atomic_write_text(target, '{"a": 1}')
    paths.atomic_write_text(target, '{"a": 2, "b": 3}')
    assert json.loads(target.read_text()) == {"a": 2, "b": 3}
    assert not (data_dir / "x.json.tmp").exists()   # temp cleaned up


def test_config_save_is_atomic(cfg, data_dir):
    cfg.set("engine.min_kills", 3)
    cfg.save()
    assert json.loads(paths.config_file().read_text())["engine"]["min_kills"] == 3


# ── per-instance buffer dirs: two recorders never share a dir ──
def test_recorders_get_distinct_buffer_dirs(cfg):
    a = recorder.BuiltinRecorder(cfg)
    b = recorder.BuiltinRecorder(cfg)
    assert a._bdir != b._bdir
    assert a._bdir.is_dir() and b._bdir.is_dir()


def test_recorder_stop_is_safe_without_start(cfg):
    r = recorder.BuiltinRecorder(cfg)
    r.stop()                                   # must not raise even if never started
    assert not r._bdir.exists()                # cleaned up


# ── pending kills are NOT lost when the recorder can't save ──
class _FailRecorder:
    def start(self): pass
    def stop(self): pass
    def save(self, seconds, out, ranges=None): return None
    def status(self): return {"backend": "fail", "capturing": False, "encoder": "x"}


class _OkRecorder:
    def start(self): pass
    def stop(self): pass
    def save(self, seconds, out: Path, ranges=None):
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(b"x" * 512)
        return out
    def status(self): return {"backend": "ok", "capturing": True, "encoder": "x"}


def _gsi(k):
    return {"player": {"match_stats": {"kills": k}, "team": "T"},
            "map": {"name": "de_dust2", "round": 1}}


def test_failed_save_keeps_pending_kills(cfg):
    cfg.set("engine.debounce_sec", 0.1)
    eng = Engine(cfg, Catalog())
    eng.recorder = _FailRecorder()
    eng.handle_payload(_gsi(0))
    eng.handle_payload(_gsi(2))
    time.sleep(0.4)                            # timer fires, save returns None
    # streak preserved (not discarded) so it can clip on a later kill
    assert eng.status()["pending_kills"] == 2
    assert eng.catalog.list() == []
    eng._timer.cancel()


def test_recorder_recovers_and_saves_same_streak_without_another_kill(cfg, monkeypatch):
    timers = []

    class Timer:
        def __init__(self, delay, action):
            self.delay = delay
            self.action = action

        def start(self):
            timers.append(self)

        def cancel(self):
            pass

    monkeypatch.setattr("aegis.engine.threading.Timer", Timer)
    cfg.set("polish.enabled", False)
    eng = Engine(cfg, Catalog())
    eng.recorder = _FailRecorder()
    eng.handle_payload(_gsi(0))
    eng.handle_payload(_gsi(2))
    timers[0].action()

    assert eng.status()["pending_kills"] == 2
    assert timers[1].delay == 2
    eng.recorder = _OkRecorder()
    timers[1].action()

    assert eng.status()["pending_kills"] == 0
    assert [clip.kills for clip in eng.catalog.list()] == [2]


def test_successful_save_consumes_pending_kills(cfg):
    cfg.set("engine.debounce_sec", 0.1)
    eng = Engine(cfg, Catalog())
    eng.recorder = _OkRecorder()
    eng.handle_payload(_gsi(0))
    eng.handle_payload(_gsi(2))
    time.sleep(0.4)
    assert eng.status()["pending_kills"] == 0
    assert len(eng.catalog.list()) == 1


def test_below_min_kills_drops_pending(cfg):
    cfg.set("engine.debounce_sec", 0.1)
    cfg.set("engine.min_kills", 2)
    eng = Engine(cfg, Catalog())
    eng.recorder = _OkRecorder()
    eng.handle_payload(_gsi(0))
    eng.handle_payload(_gsi(1))                # solo kill, below threshold
    time.sleep(0.4)
    assert eng.status()["pending_kills"] == 0   # intentionally dropped
    assert eng.catalog.list() == []


# ── Steam library detection helpers don't crash off-Windows ──
def test_detect_cs2_cfg_dir_never_raises():
    # On CI/Linux winreg is absent; must degrade to None, not raise.
    assert config.detect_cs2_cfg_dir() is None or isinstance(config.detect_cs2_cfg_dir(), Path)


# ── crash-resilience helpers ──
def test_startup_cleanup_removes_stale_buffers(data_dir):
    from aegis import app
    stale = paths.buffer_dir() / "rec_deadbeef"
    stale.mkdir(parents=True)
    (stale / "seg_000.ts").write_bytes(b"x")
    app._startup_cleanup()
    assert not stale.exists()                  # stale buffer reclaimed


def test_existing_instance_false_when_port_free():
    from aegis import app
    assert app._existing_instance(59421) is False   # nothing listening there


def test_winjob_guard_is_safe_without_handle():
    from aegis import winjob
    winjob.guard(None)                         # must not raise


def test_recorder_save_after_stop_is_graceful(cfg, tmp_path):
    r = recorder.BuiltinRecorder(cfg)
    r.stop()                                   # buffer dir removed
    assert r.save(30, tmp_path / "o.mp4") is None


def test_kill_basename_convention():
    from aegis.engine import kill_basename
    assert kill_basename("de_mirage", 4) == "mirage_4K"
    assert kill_basename("de_dust2", 1) == "dust2_1K"
    assert kill_basename("de_inferno", 5) == "inferno_ACE"
    assert kill_basename("cs_office", 2) == "office_2K"
    assert kill_basename("", 3) == "clip_3K"        # missing map -> safe default


def test_finalize_clip_gives_clean_unique_name(cfg, data_dir):
    from aegis.clips import Catalog
    from aegis.engine import Engine
    eng = Engine(cfg, Catalog())
    src1 = paths.clips_dir() / ".raw_aaa.mp4"; src1.write_bytes(b"x")
    p1 = eng._finalize_clip(src1, "de_mirage", 4)
    assert p1.name == "mirage_4K.mp4" and p1.exists() and not src1.exists()
    src2 = paths.clips_dir() / ".raw_bbb.mp4"; src2.write_bytes(b"y")
    p2 = eng._finalize_clip(src2, "de_mirage", 4)
    assert p2.name == "mirage_4K_2.mp4"             # collision gets a suffix


def test_resolve_ffmpeg_finds_bundled_in_meipass(tmp_path, monkeypatch):
    """The frozen-build regression: ffmpeg lands in _internal (sys._MEIPASS), not
    next to the .exe. resolve_ffmpeg must look there."""
    import sys
    from aegis import media
    name = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
    bundled = tmp_path / name
    bundled.write_bytes(b"x")
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path), raising=False)
    assert media.resolve_ffmpeg() == str(bundled)


def test_second_launch_finds_owner_without_cleaning_active_buffer(data_dir, monkeypatch):
    from aegis import app

    lock = data_dir / "dashboard.lock"
    opened = []
    monkeypatch.setattr(app, "_existing_instance", lambda port: port == 59422)
    monkeypatch.setattr(app.webbrowser, "open", opened.append)
    with lock.open("a+b", buffering=0) as owner:
        assert app._claim_library(owner)
        owner.write(b" 59422")
        segment = paths.buffer_dir() / "rec_live" / "seg_001.ts"
        segment.parent.mkdir()
        segment.write_bytes(b"recording")
        assert app.main(["--port", "59423"]) == 0
        assert opened == ["http://127.0.0.1:59422/"]
        assert segment.read_bytes() == b"recording"
    with lock.open("a+b", buffering=0) as restarted:
        assert app._claim_library(restarted)
