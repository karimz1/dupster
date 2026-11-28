"""Cancelling a scan: the walk reports progress, and every worker thread unwinds."""

import asyncio
import threading
import time

import pytest

from dupster.application import scanner
from dupster.application.scanner import find_duplicates_detailed_async
from dupster.domain.models import ScanCancelled
from dupster.infrastructure import filesystem
from dupster.infrastructure.filesystem import iter_entries, scan_entries
from dupster.infrastructure.hashing import bytewise_split, compute_file_hash


def _make_tree(root, files=5, size=64):
    for i in range(files):
        (root / f"f{i}.bin").write_bytes(b"x" * size)


def _wait_until(predicate, timeout=2.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.01)
    return predicate()


# ---------------------------------------------------------------------------
# Walk
# ---------------------------------------------------------------------------


def test_walk_reports_progress_with_final_count(tmp_path):
    _make_tree(tmp_path, files=7)
    calls = []

    entries = scan_entries(str(tmp_path), on_progress=lambda n, d: calls.append((n, d)))

    assert len(entries) == 7
    assert calls[-1] == (7, str(tmp_path))
    assert [n for n, _ in calls] == sorted(n for n, _ in calls)


def test_walk_stops_when_cancelled_before_start(tmp_path):
    _make_tree(tmp_path)
    cancel = threading.Event()
    cancel.set()
    with pytest.raises(ScanCancelled):
        scan_entries(str(tmp_path), cancel=cancel)


def test_walk_stops_mid_directory(monkeypatch, tmp_path):
    monkeypatch.setattr(filesystem, "_CHECK_EVERY", 4)
    _make_tree(tmp_path, files=50)
    cancel = threading.Event()
    seen = 0

    with pytest.raises(ScanCancelled):
        for _ in iter_entries(str(tmp_path), cancel=cancel):
            seen += 1
            if seen == 5:
                cancel.set()

    # It noticed at the next checkpoint, long before the directory was exhausted.
    assert seen < 50


def test_walk_progress_is_throttled(monkeypatch, tmp_path):
    monkeypatch.setattr(filesystem, "_CHECK_EVERY", 1)
    monkeypatch.setattr(filesystem, "_REPORT_INTERVAL", 3600)
    # A freshly booted machine (CI runners) has a small monotonic clock.
    # The first report must still fire, and mid-walk ticks must stay suppressed.
    monkeypatch.setattr(filesystem.time, "monotonic", lambda: 12.0)
    _make_tree(tmp_path, files=20)
    calls = []

    scan_entries(str(tmp_path), on_progress=lambda n, d: calls.append(n))

    # One report at the start plus the unconditional final one.
    assert calls == [0, 20]


# ---------------------------------------------------------------------------
# Hashing
# ---------------------------------------------------------------------------


def test_full_hash_raises_when_cancelled(tmp_path):
    p = tmp_path / "big.bin"
    p.write_bytes(b"x" * 300_000)
    cancel = threading.Event()
    cancel.set()
    with pytest.raises(ScanCancelled):
        compute_file_hash(str(p), cancel=cancel)


def test_bytewise_split_raises_when_cancelled(tmp_path):
    a = tmp_path / "a.bin"
    b = tmp_path / "b.bin"
    a.write_bytes(b"x" * 1000)
    b.write_bytes(b"x" * 1000)
    cancel = threading.Event()
    cancel.set()
    with pytest.raises(ScanCancelled):
        bytewise_split([str(a), str(b)], cancel=cancel)


# ---------------------------------------------------------------------------
# Scanner
# ---------------------------------------------------------------------------


def test_scanner_reports_walk_before_progress(tmp_path):
    _make_tree(tmp_path, files=6)
    events = []

    async def drive():
        return await find_duplicates_detailed_async(
            str(tmp_path),
            lambda i, t: events.append(("progress", i, t)),
            walk_cb=lambda n, d: events.append(("walk", n, d)),
        )

    asyncio.run(drive())

    kinds = [e[0] for e in events]
    assert "walk" in kinds and "progress" in kinds
    assert kinds.index("progress") > max(i for i, k in enumerate(kinds) if k == "walk")
    assert [e for e in events if e[0] == "walk"][-1][1] == 6


def test_scanner_raises_when_cancel_set_during_walk(monkeypatch, tmp_path):
    cancel = threading.Event()

    def blocking_walk(root, follow_symlinks=False, cancel=None, on_progress=None):
        assert cancel.wait(5), "cancel was never delivered to the walker"
        raise ScanCancelled()

    monkeypatch.setattr(scanner, "scan_entries", blocking_walk)

    async def drive():
        task = asyncio.create_task(find_duplicates_detailed_async(str(tmp_path), cancel=cancel))
        await asyncio.sleep(0.05)
        cancel.set()
        await task

    with pytest.raises(ScanCancelled):
        asyncio.run(drive())


def test_cancelling_the_task_stops_the_walker_thread(monkeypatch, tmp_path):
    finished = threading.Event()

    def blocking_walk(root, follow_symlinks=False, cancel=None, on_progress=None):
        try:
            while not cancel.is_set():
                time.sleep(0.01)
        finally:
            finished.set()
        raise ScanCancelled()

    monkeypatch.setattr(scanner, "scan_entries", blocking_walk)

    async def drive():
        task = asyncio.create_task(find_duplicates_detailed_async(str(tmp_path)))
        await asyncio.sleep(0.05)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    asyncio.run(drive())
    assert finished.wait(2), "walker thread kept running after the task was cancelled"
    assert _wait_until(
        lambda: not [t for t in threading.enumerate() if t.name.startswith("dupster-walk")]
    )


def test_cancel_during_hashing_unwinds_workers(monkeypatch, tmp_path):
    _make_tree(tmp_path, files=12, size=1000)
    cancel = threading.Event()
    started = threading.Event()
    stopped = []

    def slow_hash(path, block_size=65536, cancel=None):
        started.set()
        # Behaves like a long file: polls the flag between "blocks".
        for _ in range(500):
            if cancel is not None and cancel.is_set():
                stopped.append(path)
                raise ScanCancelled()
            time.sleep(0.01)
        return "h"

    monkeypatch.setattr(scanner, "compute_file_hash", slow_hash)
    scanner.clear_hash_cache()

    async def drive():
        task = asyncio.create_task(
            find_duplicates_detailed_async(str(tmp_path), workers=2, cancel=cancel)
        )
        while not started.is_set():
            await asyncio.sleep(0.01)
        began = time.monotonic()
        cancel.set()
        with pytest.raises(ScanCancelled):
            await task
        return time.monotonic() - began

    elapsed = asyncio.run(drive())

    assert elapsed < 1.0, "cancel should not wait for the files to finish hashing"
    assert stopped
    scanner.clear_hash_cache()


def test_queued_jobs_are_skipped_after_cancel(tmp_path):
    cancel = threading.Event()
    ran = []

    def fn(item):
        ran.append(item)
        cancel.set()
        return item

    guarded = scanner._guarded(fn, cancel)
    assert guarded(1) == 1
    with pytest.raises(ScanCancelled):
        guarded(2)
    assert ran == [1]


def test_uncancelled_scan_results_are_unchanged(tmp_path):
    (tmp_path / "a.bin").write_bytes(b"same" * 100)
    (tmp_path / "b.bin").write_bytes(b"same" * 100)
    (tmp_path / "c.bin").write_bytes(b"different" * 100)

    dupes, stats, _ = asyncio.run(
        find_duplicates_detailed_async(str(tmp_path), cancel=threading.Event())
    )

    assert sorted(len(v) for v in dupes.values()) == [2]
    assert stats.files_seen == 3
