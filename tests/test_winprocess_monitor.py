import pytest

from aegis import winprocess


def test_primary_monitor_uses_origin_and_primary_fallback(monkeypatch):
    calls = []

    def monitor_from_point(point, fallback):
        calls.append((point.x, point.y, fallback))
        return 0x1234

    monkeypatch.setattr(winprocess, "_primary_monitor_api", lambda: monitor_from_point)
    assert winprocess.primary_monitor_handle() == 0x1234
    assert calls == [(0, 0, winprocess._MONITOR_DEFAULTTOPRIMARY)]


def test_primary_monitor_failure_is_explicit(monkeypatch):
    monkeypatch.setattr(winprocess, "_primary_monitor_api", lambda: lambda *_: 0)
    with pytest.raises(OSError, match="primary display"):
        winprocess.primary_monitor_handle()
