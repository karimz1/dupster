import os
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator
from datetime import datetime
from typing import Optional

from dupster.domain.models import FileEntry, ScanCancelled

ZIP_EXT = ".zip"

# How often the walk looks at the cancel flag while inside one big directory.
_CHECK_EVERY = 256
# Minimum gap between two walk progress reports, so a huge tree does not flood the UI.
_REPORT_INTERVAL = 0.1

WalkProgressCb = Callable[[int, str], None]


def iter_entries(
    root: str,
    follow_symlinks: bool = False,
    cancel: Optional[threading.Event] = None,
    on_progress: Optional[WalkProgressCb] = None,
) -> Iterator[FileEntry]:
    """Walk `root` yielding FileEntry.

    Uses os.scandir so that size, device, inode and mtime all come from the one
    stat the directory read already performs. The previous os.walk plus
    os.path.isfile approach paid a second stat syscall for every file.

    `cancel` is polled once per directory and every few hundred entries, and
    raises ScanCancelled when set. `on_progress(files_found, directory)` is
    called at most every 100 ms, from the walking thread.
    """
    stack = [root]
    seen_dirs = set()
    found = 0
    # None means "never reported". Initialising to 0.0 is wrong: monotonic()
    # is time since boot, so on a machine that has been up longer than the
    # interval the first checkpoint always fires, and on a freshly booted
    # one (CI runners, typically) it can be suppressed for the whole walk.
    last_report = None

    def checkpoint(directory: str) -> None:
        nonlocal last_report
        if cancel is not None and cancel.is_set():
            raise ScanCancelled()
        if on_progress is not None:
            now = time.monotonic()
            if last_report is None or now - last_report >= _REPORT_INTERVAL:
                last_report = now
                on_progress(found, directory)

    while stack:
        current = stack.pop()
        checkpoint(current)
        try:
            with os.scandir(current) as it:
                for entry in it:
                    try:
                        if entry.is_dir(follow_symlinks=follow_symlinks):
                            # Guard against symlink loops when following is on.
                            if follow_symlinks:
                                key = os.path.realpath(entry.path)
                                if key in seen_dirs:
                                    continue
                                seen_dirs.add(key)
                            stack.append(entry.path)
                            continue
                        if not entry.is_file(follow_symlinks=follow_symlinks):
                            continue
                        st = entry.stat(follow_symlinks=follow_symlinks)
                    except OSError:
                        continue
                    found += 1
                    if found % _CHECK_EVERY == 0:
                        checkpoint(current)
                    yield FileEntry(
                        path=entry.path,
                        size=st.st_size,
                        dev=st.st_dev,
                        ino=st.st_ino,
                        mtime_ns=getattr(st, "st_mtime_ns", 0),
                        nlink=getattr(st, "st_nlink", 1),
                        is_zip=entry.name.lower().endswith(ZIP_EXT),
                    )
        except OSError:
            continue


def scan_entries(
    root: str,
    follow_symlinks: bool = False,
    cancel: Optional[threading.Event] = None,
    on_progress: Optional[WalkProgressCb] = None,
) -> list[FileEntry]:
    entries = list(
        iter_entries(root, follow_symlinks=follow_symlinks, cancel=cancel, on_progress=on_progress)
    )
    if on_progress is not None:
        on_progress(len(entries), root)
    return entries


def list_files(root: str) -> list[str]:
    return [e.path for e in iter_entries(root)]


def get_size(path: str) -> int:
    try:
        return os.path.getsize(path)
    except Exception:
        return 0


def get_mtime_str(path: str) -> str:
    try:
        ts = os.path.getmtime(path)
        return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return "—"


def _launch_detached(command: list[str]) -> bool:
    try:
        kwargs = {
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
        }
        if os.name == "posix":
            kwargs["start_new_session"] = True
        subprocess.Popen(command, **kwargs)
        return True
    except Exception:
        return False


def open_file(path: str) -> bool:
    if sys.platform.startswith("darwin"):
        return _launch_detached(["open", path])
    if os.name == "nt":
        try:
            os.startfile(path)  # type: ignore[attr-defined]
            return True
        except Exception:
            return False
    if os.name == "posix":
        opener = shutil.which("xdg-open")
        if not opener:
            return False
        return _launch_detached([opener, path])
    return False


def is_hidden(path: str, root: str) -> bool:
    """True when `path`, or a folder between `root` and it, is a dot-file or dot-folder.

    Hidden folders are mostly app data and caches (``.cache``, ``.git``,
    ``.local``), where removing a "duplicate" can quietly break an app.
    """
    try:
        rel = os.path.relpath(path, root)
    except ValueError:
        return False
    return any(part.startswith(".") and part not in (".", "..") for part in rel.split(os.sep))
