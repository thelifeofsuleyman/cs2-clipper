import shutil
import subprocess
from pathlib import Path

import pytest

from aegis import media


def test_stream_info_preserves_audio_when_duration_is_unavailable(monkeypatch):
    def probe(args, *, timeout, background):
        assert args[0] == "ffprobe"
        assert background
        return subprocess.CompletedProcess(
            args, 0, '{"format":{"duration":"N/A"},"streams":[{"codec_type":"audio"}]}', ""
        )

    monkeypatch.setattr(media, "_resolve_ffprobe", lambda _: "ffprobe")
    monkeypatch.setattr(media, "_run", probe)
    assert media.stream_info("ffmpeg", Path("clip.mp4")) == (0.0, True)


@pytest.mark.parametrize("use_audio", [False, True])
def test_montage_accepts_video_only_input(tmp_path, use_audio):
    bundled = Path(__file__).resolve().parents[1] / "packaging" / "vendor" / "ffmpeg.exe"
    ffmpeg = shutil.which("ffmpeg") or (str(bundled) if bundled.is_file() else None)
    if not ffmpeg:
        pytest.skip("FFmpeg is not installed")

    silent = tmp_path / "recording.mp4"
    subprocess.run(
        [ffmpeg, "-v", "error", "-f", "lavfi", "-i", "color=s=160x90:d=0.25",
         "-c:v", "libx264", str(silent)],
        check=True, timeout=15, capture_output=True,
    )
    second = silent
    if use_audio:
        second = tmp_path / "sample.mp4"
        assert media.make_test_clip(ffmpeg, second, seconds=1)

    montage = tmp_path / "montage.mp4"
    assert media.build_montage(ffmpeg, [silent, second], montage,
                               encode_args=["-c:v", "libx264", "-preset", "ultrafast"]) == montage
    duration, audio = media.stream_info(ffmpeg, montage)
    assert duration > 0.3
    assert audio is use_audio


def test_round_copy_preserves_video_and_audio_and_rejects_mixed_inputs(tmp_path):
    bundled = Path(__file__).resolve().parents[1] / "packaging" / "vendor" / "ffmpeg.exe"
    ffmpeg = shutil.which("ffmpeg") or (str(bundled) if bundled.is_file() else None)
    if not ffmpeg or not media._resolve_ffprobe(ffmpeg):
        pytest.skip("FFmpeg and FFprobe required")
    first = tmp_path / "player's first.mp4"
    second = tmp_path / "second.mp4"
    silent = tmp_path / "silent.mp4"
    output = tmp_path / "round.mp4"
    for path, color in [(first, "red"), (second, "blue"), (silent, "black")]:
        audio = [] if path == silent else ["-f", "lavfi", "-i", "sine=duration=1", "-c:a", "aac"]
        subprocess.run([ffmpeg, "-v", "error", "-f", "lavfi", "-i", f"color={color}:s=160x90:d=1",
                        *audio, "-c:v", "libx264", str(path)], check=True, timeout=15)
    assert media.copy_round_clips(ffmpeg, [first, silent], output) is None
    assert not output.exists()
    assert media.copy_round_clips(ffmpeg, [first, second], output) == pytest.approx([1, 1], abs=.05)
    duration, audio = media.stream_info(ffmpeg, output)
    assert audio and duration == pytest.approx(2, abs=.1)

    def frame_hashes(path):
        result = subprocess.run([ffmpeg, "-v", "error", "-i", str(path), "-map", "0:v",
                                 "-f", "framemd5", "-"], capture_output=True, text=True, check=True, timeout=15)
        return [line.split(",")[-1] for line in result.stdout.splitlines() if not line.startswith("#")]

    assert frame_hashes(output) == frame_hashes(first) + frame_hashes(second)


def test_share_encode_accepts_odd_source_dimensions(tmp_path):
    bundled = Path(__file__).resolve().parents[1] / "packaging" / "vendor" / "ffmpeg.exe"
    ffmpeg = shutil.which("ffmpeg") or (str(bundled) if bundled.is_file() else None)
    if not ffmpeg:
        pytest.skip("FFmpeg is not installed")

    source = tmp_path / "odd.mp4"
    output = tmp_path / "share.mp4"
    subprocess.run(
        [ffmpeg, "-v", "error", "-f", "lavfi", "-i", "testsrc=size=161x91:duration=1",
         "-pix_fmt", "yuv444p", "-c:v", "libx264", str(source)],
        check=True, timeout=15, capture_output=True,
    )
    assert media.reencode_to_fit(ffmpeg, source, output, 1_000_000)
    result = subprocess.run(
        [ffmpeg, "-v", "error", "-i", str(output), "-frames:v", "1",
         "-pix_fmt", "yuv420p", "-f", "rawvideo", "-"],
        check=True, timeout=15, capture_output=True,
    )
    assert len(result.stdout) == 162 * 92 * 3 // 2
