"""The TUI shows walk feedback and cancels the scan when the user quits."""

import asyncio
import threading
import time

import pytest

pytest.importorskip("textual")
widgets = pytest.importorskip("textual.widgets")
pilot_mod = pytest.importorskip("textual.pilot")

from dupster.application import scanner
from dupster.domain.models import ScanCancelled
from dupster.ui.tui.app import DupsterApp


def _slow_walk(started, release, finished=None):
    """A walk that reports one batch of progress, then waits to be cancelled."""

    def walk(root, follow_symlinks=False, cancel=None, on_progress=None):
        try:
            on_progress(1234, root)
            started.set()
            while not cancel.is_set() and not release.is_set():
                time.sleep(0.01)
            if cancel.is_set():
                raise ScanCancelled()
            return []
        finally:
            if finished is not None:
                finished.set()

    return walk


async def _wait_for(predicate, pilot, tries=100):
    for _ in range(tries):
        if predicate():
            return True
        await pilot.pause(0.02)
    return predicate()


def test_walk_feedback_is_shown_while_scanning(monkeypatch, tmp_path):
    started, release = threading.Event(), threading.Event()
    monkeypatch.setattr(scanner, "scan_entries", _slow_walk(started, release))

    async def drive():
        app = DupsterApp(folder=str(tmp_path))
        async with app.run_test(headless=True) as pilot:
            assert await _wait_for(started.is_set, pilot)
            summary = app.query_one("#summary", widgets.Static)
            progress = app.query_one("#progress", widgets.ProgressBar)

            def shows_count():
                return "Found 1,234 files so far" in str(summary.renderable)

            assert await _wait_for(shows_count, pilot)
            assert "Scanning" in str(summary.renderable)
            # No total yet, so the bar is indeterminate rather than stuck at 0%.
            assert progress.total is None
            release.set()
            await _wait_for(lambda: progress.total == 100, pilot)
            app.cancel_scan()

    asyncio.run(drive())


def test_scan_root_in_home_is_shown_as_tilde(monkeypatch, tmp_path):
    started, release = threading.Event(), threading.Event()
    monkeypatch.setattr(scanner, "scan_entries", _slow_walk(started, release))
    monkeypatch.setenv("HOME", str(tmp_path))

    async def drive():
        app = DupsterApp(folder=None)
        async with app.run_test(headless=True) as pilot:
            assert await _wait_for(started.is_set, pilot)
            summary = app.query_one("#summary", widgets.Static)
            assert "~" in str(summary.renderable).splitlines()[1]
            release.set()
            app.cancel_scan()

    asyncio.run(drive())


@pytest.mark.parametrize("key", ["q", "ctrl+c"])
def test_quitting_cancels_the_running_scan(monkeypatch, tmp_path, key):
    started, release, finished = threading.Event(), threading.Event(), threading.Event()
    monkeypatch.setattr(scanner, "scan_entries", _slow_walk(started, release, finished))

    async def drive():
        app = DupsterApp(folder=str(tmp_path))
        async with app.run_test(headless=True) as pilot:
            assert await _wait_for(started.is_set, pilot)
            await pilot.press(key)
            await pilot.pause()
        return app

    app = asyncio.run(drive())

    assert app._scan_cancel is not None and app._scan_cancel.is_set()
    assert finished.wait(2), "the walk thread was left running after quitting"
    assert app._scan_task.done()
    assert app.return_code == (130 if key == "ctrl+c" else 0)
    release.set()


def test_rescan_cancels_the_previous_scan(monkeypatch, tmp_path):
    started, release = threading.Event(), threading.Event()
    monkeypatch.setattr(scanner, "scan_entries", _slow_walk(started, release))

    async def drive():
        app = DupsterApp(folder=str(tmp_path))
        async with app.run_test(headless=True) as pilot:
            assert await _wait_for(started.is_set, pilot)
            first = app._scan_cancel
            started.clear()
            await pilot.press("s")
            assert await _wait_for(lambda: app._scan_cancel is not first, pilot)
            assert first.is_set()
            assert not app._scan_cancel.is_set()
            release.set()
            app.cancel_scan()

    asyncio.run(drive())
