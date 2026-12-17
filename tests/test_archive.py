from types import SimpleNamespace

import pytest

from app import archive


@pytest.fixture
def clock(monkeypatch):
    clock = SimpleNamespace(now=0.0)
    monkeypatch.setattr(archive, "time", SimpleNamespace(monotonic=lambda: clock.now))
    return clock


def test_window_rotates_once_per_interval(clock):
    window = archive.RecentWindow()
    clock.now = 89.999
    assert window.observe(100) is None
    clock.now = 90
    assert window.observe(6) is None
    clock.now = 91
    assert window.observe(20) == 6
    clock.now = 179.999
    assert window.observe(8) is None
    clock.now = 180
    assert window.observe(4) is None
    assert window.observe(10) == 4


def test_rotation_on_sampling_call_skips_empty_average(clock):
    window = archive.RecentWindow()
    window.observe(10)
    window.observe(20)
    clock.now = 90
    assert window.observe(30) is None
    assert window.observe(0) is None
    assert window.observe(6) is None
    assert window.observe(12) == 3


def test_average_uses_intermediate_counts_in_current_window(clock):
    window = archive.RecentWindow()
    results = [window.observe(n) for n in (2, 5, 100, 7, 8, 200)]
    assert results == [None, None, 3.5, None, None, 5.5]
