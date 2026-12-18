import sys
import threading
from pathlib import Path
from types import SimpleNamespace

import pytest

from aegis import recorder


# ───────── pick_encoder ─────────
def test_pick_encoder_prefers_hardware():
    enc = "V..... libx264\nV..... h264_nvenc\nV..... h264_qsv"
    assert recorder.pick_encoder(enc, "auto") == "h264_nvenc"


def test_pick_encoder_respects_explicit_choice():
    enc = "libx264\nh264_qsv\nh264_nvenc"
    assert recorder.pick_encoder(enc, "qsv") == "h264_qsv"
    assert recorder.pick_encoder(enc, "x264") == "libx264"


def test_pick_encoder_falls_back_to_x264_when_no_hardware():
    assert recorder.pick_encoder("only libx264 here", "auto") == "libx264"


def test_pick_encoder_explicit_missing_falls_back_to_best_available():
    # asked for nvenc but only qsv present -> still gets a hardware encoder
    assert recorder.pick_encoder("h264_qsv", "nvenc") == "h264_qsv"


# ───────── pick_segments ─────────
def _entries(n):
    return [(Path(f"seg_{i:03d}.ts"), float(i)) for i in range(n)]


def test_pick_segments_returns_chronological_window():
    segs = recorder.pick_segments(_entries(20), clip_seconds=10, segment_time=2)
    names = [p.name for p in segs]
    assert names == sorted(names)          # chronological
    assert "seg_019.ts" not in names       # newest (in-progress) dropped
    assert len(segs) == 6                  # ceil(10/2)+1


def test_pick_segments_handles_few_segments():
    assert recorder.pick_segments(_entries(1), 30, 2)        # doesn't crash
    assert recorder.pick_segments([], 30, 2) == []


def test_pick_segments_caps_at_available():
    segs = recorder.pick_segments(_entries(3), clip_seconds=60, segment_time=2)
    assert len(segs) <= 3


def test_spaced_kills_keep_their_own_segments():
    ranges = recorder.highlight_ranges([7, 9, 17])
    assert ranges == [(5, 10), (15, 18)]
    entries = [(path, end * 2) for path, end in _entries(11)]
    assert recorder.highlight_segments(entries, ranges, segment_time=2) == [
        Path(f"seg_{i:03d}.ts") for i in (3, 4, 5, 8, 9)
    ]
    jittered = [(path, end - 0.01) for path, end in entries]
    assert recorder.highlight_segments(jittered, ranges, segment_time=2) == [
        Path(f"seg_{i:03d}.ts") for i in (3, 4, 5, 8, 9)
    ]
    assert recorder.highlight_segments(entries[:-1], ranges, segment_time=2) == []


# ───────── build_capture_cmd ─────────
def test_build_capture_cmd_ddagrab_nvenc():
    cmd = recorder.build_capture_cmd(
        "ffmpeg", Path("/buf"), width=1280, height=720, fps=30,
        encoder="h264_nvenc", bitrate="6M", segment_time=2, segment_wrap=25)
    joined = " ".join(cmd)
    assert "ddagrab" in joined and "scale=1280:720" in joined
    assert "h264_nvenc" in cmd
    assert cmd[cmd.index("-segment_wrap") + 1] == "25"
    assert cmd[cmd.index("-force_key_frames") + 1] == "expr:gte(t,n_forced*2)"


def test_capture_candidates_fall_back_to_software_and_other_input(cfg, monkeypatch):
    monkeypatch.setattr(recorder, "_encoders_text", lambda _: "h264_nvenc\nh264_qsv\nlibx264")
    assert recorder.capture_candidates("ffmpeg", cfg) == [
        ("ddagrab-d3d11", "h264_nvenc"),
        ("gfxcapture-monitor-d3d11", "h264_nvenc"),
        ("ddagrab", "h264_nvenc"), ("ddagrab", "h264_qsv"), ("ddagrab", "libx264"),
        ("gdigrab", "h264_nvenc"), ("gdigrab", "h264_qsv"), ("gdigrab", "libx264"),
    ]


def test_direct_gpu_capture_keeps_frames_in_d3d11(cfg):
    cfg.set("recording.preset", "high")
    width, height, fps, bitrate = recorder.capture_options(cfg, "h264_nvenc")
    cmd = recorder.build_capture_cmd(
        "ffmpeg", Path("/buf"), width=width, height=height, fps=fps,
        bitrate=bitrate, encoder="h264_nvenc", segment_time=2, segment_wrap=25,
        direct_gpu=True, performance=True,
    )
    graph = cmd[cmd.index("-filter_complex") + 1]
    assert graph == "ddagrab=output_idx=0:framerate=30:draw_mouse=0"
    assert cmd[cmd.index("-preset") + 1] == "p2"
    assert fps == 30


def test_monitor_capture_preserves_30_fps_and_ddagrab_fallback(cfg, monkeypatch):
    monkeypatch.setattr(recorder, "_encoders_text", lambda _: "h264_nvenc\nlibx264")
    candidates = recorder.capture_candidates("ffmpeg", cfg)
    assert candidates[:2] == [("ddagrab-d3d11", "h264_nvenc"),
                              ("gfxcapture-monitor-d3d11", "h264_nvenc")]
    cmd = recorder.build_capture_cmd(
        "ffmpeg", Path("/buf"), width=1600, height=900, fps=30,
        bitrate="10M", encoder="h264_nvenc", segment_time=2, segment_wrap=25,
        direct_gpu=True, performance=True, monitor_handle=12345)
    assert cmd[cmd.index("-filter_complex") + 1] == (
        "gfxcapture=hmonitor=12345:max_framerate=30:capture_cursor=0")
    assert cmd[cmd.index("-r") + 1] == "30"
    assert cmd[cmd.index("-g") + 1] == "60"


def test_fixed_quality_remains_available(cfg, monkeypatch):
    cfg.set("recording.prioritize_game_fps", False)
    cfg.set("recording.preset", "high")
    monkeypatch.setattr(recorder, "_encoders_text", lambda _: "h264_nvenc\nlibx264")
    assert recorder.capture_candidates("ffmpeg", cfg)[0] == ("ddagrab", "h264_nvenc")
    assert recorder.capture_options(cfg, "h264_nvenc") == recorder.PRESETS["high"]


def test_build_capture_cmd_gdigrab_fallback_source_res():
    cmd = recorder.build_capture_cmd(
        "ffmpeg", Path("/buf"), width=0, height=0, fps=60,
        encoder="libx264", bitrate="16M", segment_time=2, segment_wrap=25,
        use_ddagrab=False)
    assert "gdigrab" in " ".join(cmd)
    assert "-vf" not in cmd                 # no scaling at source resolution
    assert "libx264" in cmd


# ───────── backend selection ─────────
def test_make_recorder_defaults_to_builtin(cfg):
    assert isinstance(recorder.make_recorder(cfg), recorder.BuiltinRecorder)


def test_make_recorder_obs_backend(cfg):
    cfg.set("recording.backend", "obs")
    assert isinstance(recorder.make_recorder(cfg), recorder.ObsRecorder)


def test_builtin_save_without_capture_returns_none(cfg, tmp_path):
    rec = recorder.BuiltinRecorder(cfg)
    # never started -> no process -> graceful None, no exception
    assert rec.save(30, tmp_path / "out.mp4") is None
    assert rec.status()["backend"] == "builtin"


def test_warmup_save_warning_disappears_when_segments_are_ready(cfg, monkeypatch):
    rec = recorder.BuiltinRecorder(cfg)
    rec._proc = SimpleNamespace(poll=lambda: None)
    rec._stage = "ready"
    rec._save_error = "The replay buffer is still warming up."
    segments = []
    monkeypatch.setattr(rec, "_segment_entries", lambda: segments)
    assert rec.status()["save_error"] == "The replay buffer is still warming up."
    segments.extend([(Path("first.ts"), 1), (Path("second.ts"), 2)])
    assert rec.status()["save_error"] == ""
    rec._save_error = "The save drive is full."
    assert rec.status()["save_error"] == "The save drive is full."


@pytest.mark.parametrize("prioritize_fps", [False, True])
def test_live_replay_mux_respects_game_fps_setting(cfg, tmp_path, monkeypatch, prioritize_fps):
    cfg.set("recording.prioritize_game_fps", prioritize_fps)
    rec = recorder.BuiltinRecorder(cfg)
    rec._proc = SimpleNamespace(poll=lambda: None)
    rec._speaker = SimpleNamespace(write=lambda spans, path: path.write_bytes(b"audio"))
    monkeypatch.setattr(recorder.media, "resolve_ffmpeg", lambda _: "ffmpeg")
    monkeypatch.setattr(recorder, "time", SimpleNamespace(monotonic=lambda: 20, time=lambda: 20))
    segments = [(rec._bdir / f"seg_{i:03d}.ts", end * 10**9)
                for i, end in enumerate((14, 16, 18, 20))]
    for path, _ in segments:
        path.write_bytes(b"segment")
    monkeypatch.setattr(rec, "_segment_entries", lambda: segments)

    commands = []

    def remux(cmd, *, timeout, background):
        assert background is prioritize_fps
        commands.append(cmd)
        if "-c:a" in cmd:
            return SimpleNamespace(returncode=1, stderr="audio mux failed")
        Path(cmd[-1]).write_bytes(b"replay")
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(recorder.media, "_run", remux)
    output = tmp_path / "replay.mp4"
    assert rec.save(30, output, [(13, 16)]) == output
    assert len(commands) == 2
    assert "-c:a" in commands[0]


def test_manual_save_uses_request_time_even_with_one_segment(cfg, tmp_path, monkeypatch):
    rec = recorder.BuiltinRecorder(cfg)
    rec._stage = "ready"
    rec._proc = SimpleNamespace(poll=lambda: None)
    now = [20.0]
    monkeypatch.setattr(recorder, "time", SimpleNamespace(monotonic=lambda: now[0], time=lambda: now[0]))
    monkeypatch.setattr(recorder.media, "resolve_ffmpeg", lambda _: "ffmpeg")
    first = rec._bdir / "seg_000.ts"
    second = rec._bdir / "seg_001.ts"
    first.write_bytes(b"requested segment")
    entries = [(first, 20_000_000_000)]
    monkeypatch.setattr(rec, "_segment_entries", lambda: entries.copy())

    def next_write(delay):
        assert delay == 0.1
        now[0] += delay
        second.write_bytes(b"next segment")
        entries.append((second, 20_100_000_000))
        return False

    def remux(cmd, **kwargs):
        listing = Path(cmd[cmd.index("-i") + 1])
        assert (listing.parent / "clip_000.ts").read_bytes() == b"requested segment"
        Path(cmd[-1]).write_bytes(b"replay")
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(rec._stop, "wait", next_write)
    monkeypatch.setattr(recorder.media, "_run", remux)
    output = tmp_path / "replay.mp4"
    assert rec.save(30, output) == output
    assert rec.last_saved_spans == ((18.0, 20.0),)


def test_completed_buffer_can_be_saved_after_game_closes(cfg, tmp_path, monkeypatch):
    rec = recorder.BuiltinRecorder(cfg)
    rec._stage = "ready"
    rec._proc = SimpleNamespace(poll=lambda: None)
    now = [100.0]
    monkeypatch.setattr(recorder, "time", SimpleNamespace(monotonic=lambda: now[0], time=lambda: now[0]))
    monkeypatch.setattr(rec, "_terminate", lambda _: None)
    monkeypatch.setattr(recorder.media, "resolve_ffmpeg", lambda _: "ffmpeg")
    for i in range(3):
        (rec._bdir / f"seg_{i:03d}.ts").write_bytes(b"segment")

    def remux(cmd, **_):
        listing = Path(cmd[cmd.index("-i") + 1]).read_text()
        assert listing.count("file ") == 2   # Skip the unfinished segment.
        Path(cmd[-1]).write_bytes(b"replay")
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(recorder.media, "_run", remux)
    rec._game_closed()
    status = rec.status()
    assert status["capturing"] is False
    assert status["replay_available"] and status["replay_expires_in"] == 30
    assert rec.save(30, tmp_path / "replay.mp4") == tmp_path / "replay.mp4"

    now[0] += recorder.REPLAY_GRACE_SECONDS
    rec._game_closed()
    assert not rec.status()["replay_available"]
    assert rec.save(30, tmp_path / "expired.mp4") is None
    assert not list(rec._bdir.glob("seg_*.ts"))


@pytest.mark.skipif(sys.platform != "win32", reason="Windows process table")
def test_game_detection_matches_exact_process_name():
    assert recorder._process_running(Path(sys.executable).name.upper())
    assert not recorder._process_running("aegis-nonexistent-game-process.exe")


def test_process_detection_failure_cannot_start_recording(cfg, monkeypatch):
    rec = recorder.BuiltinRecorder(cfg)

    def fail(_):
        raise OSError("process snapshot unavailable")

    monkeypatch.setattr(recorder, "_process_running", fail)
    monkeypatch.setattr(rec, "_spawn", lambda *_: pytest.fail("Cannot record without a process match"))
    monkeypatch.setattr(rec._stop, "wait", lambda _: rec._stop.set())
    rec._run()
    assert not rec.status()["capturing"]
    assert "Windows could not check" in rec.status()["detail"]


def test_stalled_buffer_is_detected_even_if_current_segment_keeps_changing(cfg, monkeypatch):
    rec = recorder.BuiltinRecorder(cfg)
    rec._stage = "starting"
    rec._last_segment_at = 10.0
    closed, current = rec._bdir / "seg_001.ts", rec._bdir / "seg_002.ts"
    entries = [(closed, 100), (current, 110)]
    monkeypatch.setattr(rec, "_segment_entries", lambda: entries)
    monkeypatch.setattr(recorder.time, "monotonic", lambda: 12.0)
    assert not rec._check_segment_progress(2)
    assert rec._stage == "ready"

    monkeypatch.setattr(recorder.time, "monotonic", lambda: 23.0)
    entries[-1] = (current, 999)
    assert "stopped writing" in rec._check_segment_progress(2)


def test_slow_encoder_launch_does_not_block_recorder_status(cfg, monkeypatch):
    rec = recorder.BuiltinRecorder(cfg)
    entered, release, answered, terminated = (threading.Event() for _ in range(4))
    captured_status = {}

    def launch(*args, **kwargs):
        entered.set()
        assert release.wait(4)
        return object()

    def report():
        captured_status.update(rec.status())
        answered.set()

    monkeypatch.setattr(recorder.subprocess, "Popen", launch)
    monkeypatch.setattr("aegis.winjob.guard", lambda _: None)
    monkeypatch.setattr(rec, "_terminate", lambda _: terminated.set())
    spawn = threading.Thread(target=rec._spawn, args=("ffmpeg", "ddagrab", "libx264", 2))
    spawn.start()
    try:
        assert entered.wait(2)
        query = threading.Thread(target=report)
        query.start()
        assert answered.wait(1)
        assert captured_status["state"] == "starting"
        rec._stop.set()
    finally:
        release.set()
        spawn.join(5)
    query.join(2)
    assert terminated.is_set()
    assert rec._proc is None


def test_encoder_probe_retries_failures_and_refreshes_replaced_binary(tmp_path, monkeypatch):
    binary = tmp_path / "ffmpeg.exe"
    binary.write_bytes(b"first")
    calls = []

    def probe(*args, **kwargs):
        calls.append(args)
        if len(calls) == 1:
            raise OSError("temporary failure")
        return SimpleNamespace(stdout=binary.read_text())

    monkeypatch.setattr(recorder.subprocess, "run", probe)
    assert recorder._encoders_text(str(binary)) == ""
    assert recorder._encoders_text(str(binary)) == "first"
    assert recorder._encoders_text(str(binary)) == "first"
    binary.write_bytes(b"replacement")
    assert recorder._encoders_text(str(binary)) == "replacement"
    assert len(calls) == 3


def test_closed_buffer_keeps_final_kill_and_avoids_repeated_audio():
    entries = [(Path("third.ts"), 15.0), (Path("first.ts"), 12.0), (Path("second.ts"), 14.99)]
    closed = recorder._closed_segment_times(entries, 2, 0.5)
    assert [end for _, end in closed] == [12.0, 14.5, 15.0]
    ranges = [(13, 16.8)]  # Last kill at 14.8, capture ended during post-roll.
    assert recorder.highlight_segments(closed, ranges, 2, after=2) == []
    assert recorder.highlight_segments(closed, ranges, 2, after=2, final_duration=.5) == [
        Path("second.ts"), Path("third.ts")]
    assert recorder.highlight_segments(closed, [(14, 18)], 2, after=2, final_duration=.5) == []
    assert recorder.pick_segments(closed, 30, 2, finalized=True)[-1] == Path("third.ts")


def test_focus_loss_waits_for_game_exit_before_flushing_round(cfg, monkeypatch):
    exits = []
    rec = recorder.BuiltinRecorder(cfg, on_game_exit=lambda: exits.append(True))
    rec._stage = "ready"
    rec._proc = SimpleNamespace(poll=lambda: None)
    monkeypatch.setattr(rec, "_terminate", lambda _: None)
    now = [100.0]
    monkeypatch.setattr(recorder, "time", SimpleNamespace(monotonic=lambda: now[0]))
    monkeypatch.setattr(recorder, "_process_running", lambda _: True)
    rec._game_closed("paused_window")
    assert exits == []
    monkeypatch.setattr(recorder, "_process_running", lambda _: False)
    now[0] += 3
    rec._game_closed("paused_window")
    now[0] += 3
    rec._game_closed("paused_window")
    assert exits == [True]


def test_clean_shutdown_includes_short_final_segment_in_saved_timeline(cfg, tmp_path, monkeypatch):
    import io

    rec = recorder.BuiltinRecorder(cfg)
    rec._stage = "ready"
    commands = io.BytesIO()

    class Capture:
        stdin = commands
        returncode = None

        def poll(self):
            return self.returncode

        def wait(self, timeout):
            assert self.stdin.getvalue() == b"q"
            self.returncode = 0
            return 0

    rec._proc = Capture()
    files = [rec._bdir / f"seg_{i:03d}.ts" for i in range(2)]
    for path in files:
        path.write_bytes(b"video")
    monkeypatch.setattr(recorder, "time", SimpleNamespace(monotonic=lambda: 15, time=lambda: 15))
    monkeypatch.setattr(rec, "_segment_entries", lambda: [(files[0], 14_990_000_000), (files[1], 15_000_000_000)])
    monkeypatch.setattr(recorder.media, "resolve_ffmpeg", lambda _: "ffmpeg")
    monkeypatch.setattr(recorder.media, "probe_duration", lambda *_: 0.5)

    def remux(cmd, **kwargs):
        listing = Path(cmd[cmd.index("-i") + 1]).read_text()
        assert listing.count("file ") == 2
        Path(cmd[-1]).write_bytes(b"replay")
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(recorder.media, "_run", remux)
    rec._game_closed()
    output = tmp_path / "last-round.mp4"
    after = cfg.highlight_padding()[1]
    assert rec.save(30, output, [(13, 14.8 + after)]) == output
    assert rec.last_saved_spans == ((12.5, 14.5), (14.5, 15.0))


def test_obs_status_attempts_one_connection_and_recovers_after_disconnect(cfg, monkeypatch):
    from aegis import obs_client

    attempts = []
    disconnected = []
    active = SimpleNamespace(output_active=True)

    def lost():
        raise OSError("OBS exited")

    def connect(**kwargs):
        attempts.append(kwargs)
        if len(attempts) == 1:
            raise OSError("OBS closed")
        status = lost if len(attempts) == 2 else lambda: active
        return SimpleNamespace(get_replay_buffer_status=status, disconnect=lambda: disconnected.append(True))

    monkeypatch.setattr(obs_client, "ReqClient", connect)
    obs = recorder.ObsRecorder(cfg)
    assert not obs.status()["obs_connected"]
    assert len(attempts) == 1
    assert not obs.status()["obs_connected"]
    assert disconnected == [True]
    assert obs.status()["capturing"]
    assert len(attempts) == 3
    obs.stop()
    assert disconnected == [True, True]
    assert not obs.status()["obs_connected"]
    assert len(attempts) == 3
    obs.start()
    assert obs.status()["capturing"]
    assert len(attempts) == 4


def test_obs_replay_wait_checks_for_stable_file_within_timeout(tmp_path, monkeypatch):
    import os

    clock = [0.0]
    old = tmp_path / "old.mp4"
    old.write_bytes(b"old")
    os.utime(old, (1, 1))
    new = tmp_path / "new.mkv"

    def sleep(delay):
        clock[0] += delay
        new.write_bytes(b"replay")
        os.utime(new, (2, 2))

    monkeypatch.setattr(recorder, "time", SimpleNamespace(monotonic=lambda: clock[0], sleep=sleep))
    assert recorder._wait_for_new_clip(tmp_path, 2, 2) == new

    def keep_writing(delay):
        clock[0] += delay
        new.write_bytes(new.read_bytes() + b"data")

    monkeypatch.setattr(recorder.time, "sleep", keep_writing)
    started = clock[0]
    assert recorder._wait_for_new_clip(tmp_path, 1, 2) is None
    assert clock[0] - started == 1


def test_obs_replay_rescans_when_candidate_disappears(tmp_path, monkeypatch):
    clock = [0.0]
    first = tmp_path / "first.mp4"
    final = tmp_path / "final.mkv"
    first.write_bytes(b"partial")

    def sleep(delay):
        clock[0] += delay
        if first.exists():
            first.unlink()
            final.write_bytes(b"completed replay")

    scan = recorder._latest_obs_file
    scanned = []

    def count_scans(*args):
        scanned.append(clock[0])
        return scan(*args)

    monkeypatch.setattr(recorder, "_latest_obs_file", count_scans)
    monkeypatch.setattr(recorder, "time", SimpleNamespace(monotonic=lambda: clock[0], sleep=sleep))
    assert recorder._wait_for_new_clip(tmp_path, 3, 0) == final
    assert len(scanned) == 2  # Initial scan and replacement only.


def test_obs_replay_ignores_an_old_file_replaced_at_the_candidate_path(tmp_path, monkeypatch):
    import os

    clock = [0.0]
    candidate = tmp_path / "candidate.mp4"
    final = tmp_path / "final.mkv"
    candidate.write_bytes(b"fresh")
    os.utime(candidate, (3, 3))

    def sleep(delay):
        clock[0] += delay
        if not final.exists():
            candidate.write_bytes(b"old")
            os.utime(candidate, (1, 1))
            final.write_bytes(b"completed replay")
            os.utime(final, (4, 4))

    monkeypatch.setattr(recorder, "time", SimpleNamespace(monotonic=lambda: clock[0], sleep=sleep))
    assert recorder._wait_for_new_clip(tmp_path, 3, 2) == final
