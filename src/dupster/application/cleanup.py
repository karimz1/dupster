"""Removing duplicates, safely.

This is the only place in Dupster that removes files. Every frontend builds a
plan of `PlanItem`s (what to keep, what to remove) and hands it to
`execute_plan`, which

  * refuses a plan that would remove every copy of a file,
  * refuses OS-protected paths and paths that are not plain files any more,
  * refuses to remove a path that is physically the same file as its keeper,
  * skips files that changed since the scan (different size),
  * moves files to the system Trash by default, or deletes them permanently
    only when asked to, and
  * can do a dry run that reports exactly what would happen without touching
    anything.

Files moved to the Trash are remembered with their new location, so
`purge_trashed` can later delete exactly those files for good (and nothing
else in the Trash) once the user asks to free the space, and
`restore_trashed` can put them back where they were.

`remove_empty_folders` optionally tidies up the folders a cleanup left empty,
never above or at the scanned folder and never in protected system folders.
"""

import os
import shutil
import stat
import time
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from dupster.infrastructure.safety import is_os_protected

# Moves a file to the Trash. May return the file's new path inside the Trash,
# which makes a later "free up space now" possible; None means "unknown".
TrashFn = Callable[[str], Optional[str]]
ProgressFn = Callable[[int, int], None]


class RemovalMode(str, Enum):
    TRASH = "trash"
    DELETE = "delete"


class UnsafePlanError(ValueError):
    """The plan itself is unsafe, so nothing was removed."""


class TrashUnavailableError(RuntimeError):
    """Move-to-trash was requested but no trash backend is available."""


@dataclass(frozen=True)
class PlanItem:
    """One duplicate group: the copies that stay and the copies that go."""

    group: int
    keep: tuple[str, ...]
    remove: tuple[str, ...]
    # Size every file had at scan time. 0 means unknown and skips the check.
    expected_size: int = 0


@dataclass(frozen=True)
class TrashedFile:
    """A file Dupster moved to the Trash, and how to recognise it there."""

    original: str
    location: str
    size: int
    device: int = 0
    inode: int = 0
    mtime_ns: int = 0
    is_dir: bool = False  # an empty folder removed after its duplicates


@dataclass
class CleanupReport:
    mode: RemovalMode
    dry_run: bool
    removed: list[str] = field(default_factory=list)
    failed: list[tuple[str, str]] = field(default_factory=list)
    bytes_reclaimed: int = 0
    trashed: list[TrashedFile] = field(default_factory=list)
    removed_folders: list[str] = field(default_factory=list)

    @property
    def removed_count(self) -> int:
        return len(self.removed)

    @property
    def ok(self) -> bool:
        return not self.failed


def plan_from_dicts(plan: Iterable[dict]) -> list[PlanItem]:
    """Adapt the planner's `{"group", "keep", "delete"}` dicts."""
    items = []
    for entry in plan:
        keep = entry["keep"]
        keep_paths = (keep,) if isinstance(keep, str) else tuple(keep)
        items.append(PlanItem(group=entry["group"], keep=keep_paths, remove=tuple(entry["delete"])))
    return items


def plan_from_marks(groups: Iterable[tuple[int, Sequence[str], int]], marked: set) -> list:
    """Build a plan from (group index, paths, size) triples and a set of marked paths.

    Groups without a marked path are left out. A group whose every path is
    marked is kept in the plan unchanged, so `validate_plan` rejects it loudly
    instead of the caller silently dropping it.
    """
    items = []
    for index, paths, size in groups:
        remove = tuple(p for p in paths if p in marked)
        if not remove:
            continue
        keep = tuple(p for p in paths if p not in marked)
        items.append(PlanItem(group=index, keep=keep, remove=remove, expected_size=size))
    return items


def default_trash() -> Optional[TrashFn]:
    """The send2trash backend when it is installed, else None."""
    try:
        from send2trash import send2trash  # type: ignore[import-not-found]
    except ImportError:
        return None
    return send2trash


def validate_plan(items: Sequence[PlanItem]) -> None:
    """Raise UnsafePlanError unless every group keeps at least one real copy."""
    seen: set[str] = set()
    for item in items:
        if not item.keep:
            raise UnsafePlanError(f"Group {item.group}: every copy is selected, keep at least one.")
        overlap = set(item.keep) & set(item.remove)
        if overlap:
            raise UnsafePlanError(
                f"Group {item.group}: {sorted(overlap)[0]} is marked as both keep and remove."
            )
        if not any(os.path.isfile(p) and not os.path.islink(p) for p in item.keep):
            raise UnsafePlanError(
                f"Group {item.group}: none of the files to keep exists any more, nothing removed."
            )
        for path in item.remove:
            if path in seen:
                raise UnsafePlanError(f"{path} appears in more than one group.")
            seen.add(path)
            if is_os_protected(path):
                raise UnsafePlanError(f"{path} is a protected system file.")


def _same_physical_file(path: str, keepers: Sequence[str]) -> bool:
    """True when removing `path` would remove the data of a keeper too.

    Hardlinks are fine, the data survives through the other link. What is not
    fine is the same single link reached under two names (a bind mount, or a
    case-insensitive volume), where removing one name loses the only copy.
    """
    try:
        st = os.stat(path)
    except OSError:
        return False
    if st.st_nlink > 1:
        return False
    for keep in keepers:
        try:
            if os.path.samefile(path, keep):
                return True
        except OSError:
            continue
    return False


def _check_removable(path: str, item: PlanItem) -> tuple[Optional[str], int, bool]:
    """Return (problem, size, is_last_link) for one path, problem None when it may go."""
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        return "File no longer exists.", 0, False
    except OSError as exc:
        return str(exc), 0, False
    if not stat.S_ISREG(st.st_mode):
        return "Not a regular file any more.", 0, False
    if item.expected_size and st.st_size != item.expected_size:
        return "File changed since the scan.", 0, False
    if _same_physical_file(path, item.keep):
        return "This is the same file as the copy you keep.", 0, False
    return None, st.st_size, st.st_nlink <= 1


def execute_plan(
    items: Sequence[PlanItem],
    *,
    mode: RemovalMode = RemovalMode.TRASH,
    dry_run: bool = False,
    trash: Optional[TrashFn] = None,
    on_progress: Optional[ProgressFn] = None,
) -> CleanupReport:
    """Apply `items`. Trash is the default; `dry_run=True` touches nothing.

    The whole plan is validated before the first file is touched. Per-file
    problems (a file vanished, changed, or the OS refused) are reported in
    `failed` and do not stop the rest.
    """
    mode = RemovalMode(mode)
    validate_plan(items)
    if mode is RemovalMode.TRASH and not dry_run:
        trash = trash or default_trash()
        if trash is None:
            raise TrashUnavailableError(
                "Moving to the Trash is not available. Install send2trash or use delete mode."
            )
    report = CleanupReport(mode=mode, dry_run=dry_run)
    total = sum(len(item.remove) for item in items)
    done = 0
    for item in items:
        for path in item.remove:
            problem, size, last_link = _check_removable(path, item)
            if problem is None and not dry_run:
                try:
                    if mode is RemovalMode.TRASH:
                        before = os.lstat(path)
                        location = trash(path)  # type: ignore[misc]
                        if isinstance(location, str) and location and location != path:
                            report.trashed.append(
                                TrashedFile(
                                    original=path,
                                    location=location,
                                    size=before.st_size,
                                    device=before.st_dev,
                                    inode=before.st_ino,
                                    mtime_ns=before.st_mtime_ns,
                                )
                            )
                    else:
                        os.remove(path)
                except Exception as exc:  # noqa: BLE001 - report every OS refusal
                    problem = str(exc) or exc.__class__.__name__
            if problem is None:
                report.removed.append(path)
                # A hardlink frees nothing while another link still holds the data.
                if last_link:
                    report.bytes_reclaimed += size
            else:
                report.failed.append((path, problem))
            done += 1
            if on_progress is not None:
                on_progress(done, total)
    return report


# ------------------------------------------------------------ free up space
_FILE_MISSING_FROM_TRASH = "This file is no longer in the Trash."
_FOLDER_MISSING_FROM_TRASH = "This folder is no longer in the Trash."
TRASH_ACCESS_DENIED = "Access to this item in the Trash was denied."
_WINDOWS_FILE_LOCK_ERRORS = (32, 33)  # ERROR_SHARING_VIOLATION, ERROR_LOCK_VIOLATION


@dataclass
class PurgeReport:
    removed: list[str] = field(default_factory=list)  # original paths
    failed: list[tuple[str, str]] = field(default_factory=list)
    bytes_freed: int = 0
    removed_folders: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)  # original paths already gone from the Trash
    failed_folder_count: int = 0


def _parts(path: str) -> list[str]:
    return [p for p in os.path.normpath(path).replace("\\", "/").split("/") if p]


def is_trash_location(path: str) -> bool:
    """True for a path inside a system Trash / Recycle Bin folder."""
    parts = _parts(path)
    lowered = [p.lower() for p in parts]
    for i, part in enumerate(lowered[:-1]):
        # freedesktop: ~/.local/share/Trash/files/x or <mount>/.Trash-1000/files/x
        nxt = lowered[i + 1]
        if (
            (part == "trash" or part.startswith(".trash-"))
            and nxt == "files"
            and i + 2 < len(parts)
        ):
            return True
        if part == ".trash":  # macOS ~/.Trash/x, <volume>/.Trashes/<uid>/x
            return True
        if part == ".trashes":
            return True
        if part == "$recycle.bin":  # Windows <drive>:\$Recycle.Bin\<SID>\$Rxxxxxx.ext
            return True
    return False


def trash_companions(location: str) -> list[str]:
    """Bookkeeping files the Trash keeps next to a trashed file."""
    folder, name = os.path.split(location)
    out = []
    if os.path.basename(folder).lower() == "files":  # freedesktop .trashinfo
        out.append(os.path.join(os.path.dirname(folder), "info", name + ".trashinfo"))
    if name.upper().startswith("$R") and "$recycle.bin" in location.lower():
        out.append(os.path.join(folder, "$I" + name[2:]))
    return out


def _still_ours(entry: TrashedFile) -> Optional[str]:
    """None when `entry.location` is still the file Dupster trashed, else why not."""
    if not is_trash_location(entry.location):
        return "This file is not in the Trash."
    try:
        st = os.lstat(entry.location)
    except FileNotFoundError:
        return _FILE_MISSING_FROM_TRASH
    except OSError as exc:
        return str(exc) or "The Trash could not be read."
    if not stat.S_ISREG(st.st_mode):
        return "This is not a regular file any more."
    if st.st_size != entry.size:
        return "This file changed after it was moved to the Trash."
    # Moving into the Trash is a rename, which keeps the modification time (and,
    # on the same volume, the inode). Inode numbers get reused, so they only add
    # to the check; the timestamp must always match.
    other_inode = entry.inode and st.st_dev == entry.device and st.st_ino != entry.inode
    if st.st_mtime_ns != entry.mtime_ns or other_inode:
        return "This file could not be matched to the one Dupster moved."
    return None


def _purge_error(exc: Exception, fallback: str) -> str:
    winerror = getattr(exc, "winerror", None)
    if winerror == 5 or (winerror is None and isinstance(exc, PermissionError)):
        return TRASH_ACCESS_DENIED
    return str(exc) or fallback


def _purge_file(entry: TrashedFile, delete: Callable[[str], None]) -> Optional[str]:
    for delay in (0, 0.15):
        if delay:
            time.sleep(delay)
        problem = _still_ours(entry)
        if problem is not None:
            return problem
        try:
            delete(entry.location)
        except FileNotFoundError:
            return _FILE_MISSING_FROM_TRASH
        except Exception as exc:  # noqa: BLE001 - report the OS error or a custom deleter's error
            if not delay and getattr(exc, "winerror", None) in _WINDOWS_FILE_LOCK_ERRORS:
                continue
            return _purge_error(exc, exc.__class__.__name__)
        return None


def purge_trashed(
    entries: Sequence[TrashedFile],
    *,
    delete: Callable[[str], None] = os.remove,
    on_progress: Optional[ProgressFn] = None,
) -> PurgeReport:
    """Permanently delete exactly the files Dupster moved to the Trash.

    Already missing entries are tracked without counting them as deleted by
    this run. Files that changed since they were trashed are left alone.
    """
    report = PurgeReport()
    total = len(entries)
    for done, entry in enumerate(entries, start=1):
        problem = _purge_folder(entry) if entry.is_dir else _purge_file(entry, delete)
        if problem in (_FILE_MISSING_FROM_TRASH, _FOLDER_MISSING_FROM_TRASH):
            report.missing.append(entry.original)
        elif problem is not None:
            report.failed.append((entry.original, problem))
            report.failed_folder_count += int(entry.is_dir)
        elif entry.is_dir:
            report.removed_folders.append(entry.original)
        else:
            for extra in trash_companions(entry.location):
                try:
                    if os.path.isfile(extra):
                        delete(extra)
                except OSError:
                    pass  # the data is gone; a stale entry is harmless
            report.removed.append(entry.original)
            report.bytes_freed += entry.size
        if on_progress is not None:
            on_progress(done, total)
    return report


# ------------------------------------------------------------ empty folders
# Files the OS drops into folders by itself. A folder holding only these counts
# as empty; anything else (hidden files included) keeps the folder.
IGNORABLE_FILES = frozenset({".ds_store", "thumbs.db", "desktop.ini"})


def _inside(path: str, root: str) -> bool:
    """True when `path` is strictly below `root`."""
    path, root = os.path.normcase(os.path.abspath(path)), os.path.normcase(os.path.abspath(root))
    if path == root:
        return False
    try:
        return os.path.commonpath([path, root]) == root
    except ValueError:  # different drives
        return False


def folder_is_empty(path: str) -> bool:
    """No files or folders at all, apart from the OS's own junk files."""
    try:
        return _folder_contains_only_junk(path)
    except OSError:
        return False


def _folder_contains_only_junk(path: str) -> bool:
    with os.scandir(path) as entries:
        return all(
            entry.name.lower() in IGNORABLE_FILES and entry.is_file(follow_symlinks=False)
            for entry in entries
        )


def empty_folder_candidates(removed: Iterable[str], root: str) -> list[str]:
    """Folders of removed files and their parents, strictly inside `root`.

    Deepest first, so a parent is only looked at after its children."""
    out: set[str] = set()
    for path in removed:
        folder = os.path.dirname(os.path.abspath(path))
        while _inside(folder, root) and folder not in out:
            out.add(folder)
            folder = os.path.dirname(folder)
    return sorted(out, key=lambda p: (-len(_parts(p)), p))


def remove_empty_folders(
    removed: Iterable[str],
    root: str,
    *,
    mode: RemovalMode = RemovalMode.TRASH,
    trash: Optional[TrashFn] = None,
    report: Optional[CleanupReport] = None,
) -> CleanupReport:
    """Remove the folders `removed` files left empty, walking up to `root`.

    `root` itself, anything outside it, symlinks and protected system folders
    are never touched. In trash mode folders go to the Trash (recoverable,
    recorded in `report.trashed` with ``is_dir``); in delete mode the junk
    files are deleted and the folder is removed.
    """
    mode = RemovalMode(mode)
    report = report or CleanupReport(mode=mode, dry_run=False)
    if mode is RemovalMode.TRASH:
        trash = trash or default_trash()
        if trash is None:
            raise TrashUnavailableError("Moving to the Trash is not available.")
    for folder in empty_folder_candidates(removed, root):
        if os.path.islink(folder) or not os.path.isdir(folder):
            continue
        if is_os_protected(folder) or is_os_protected(folder + os.sep):
            continue
        if not folder_is_empty(folder):
            continue
        try:
            if mode is RemovalMode.TRASH:
                st = os.lstat(folder)
                location = trash(folder)  # type: ignore[misc]
                if isinstance(location, str) and location and location != folder:
                    report.trashed.append(
                        TrashedFile(
                            original=folder,
                            location=location,
                            size=0,
                            device=st.st_dev,
                            inode=st.st_ino,
                            is_dir=True,
                        )
                    )
            else:
                with os.scandir(folder) as it:
                    junk = [e.path for e in it]
                for path in junk:
                    os.remove(path)
                os.rmdir(folder)
        except Exception as exc:  # noqa: BLE001
            report.failed.append((folder, str(exc) or exc.__class__.__name__))
            continue
        report.removed_folders.append(folder)
    return report


def _purge_folder(entry: TrashedFile) -> Optional[str]:
    """Delete an empty folder Dupster moved to the Trash, if it is still empty."""
    if not is_trash_location(entry.location):
        return "This folder is not in the Trash."
    try:
        st = os.lstat(entry.location)
    except FileNotFoundError:
        return _FOLDER_MISSING_FROM_TRASH
    except OSError as exc:
        return _purge_error(exc, "The Trash could not be read.")
    if not stat.S_ISDIR(st.st_mode):
        return "This is not a folder any more."
    try:
        if not _folder_contains_only_junk(entry.location):
            return "This folder is not empty any more."
        shutil.rmtree(entry.location)
    except FileNotFoundError:
        return _FOLDER_MISSING_FROM_TRASH
    except OSError as exc:
        return _purge_error(exc, "The folder could not be deleted.")
    for extra in trash_companions(entry.location):
        try:
            if os.path.isfile(extra):
                os.remove(extra)
        except OSError:
            pass
    return None


# ------------------------------------------------------------------- undo
@dataclass
class RestoreReport:
    restored: list[str] = field(default_factory=list)  # original paths, files only
    restored_folders: list[str] = field(default_factory=list)
    failed: list[tuple[str, str]] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.failed


def _move_back(location: str, original: str) -> None:
    os.makedirs(os.path.dirname(original), exist_ok=True)
    shutil.move(location, original)
    for extra in trash_companions(location):
        try:
            if os.path.isfile(extra):
                os.remove(extra)
        except OSError:
            pass  # a stale Trash entry is harmless


def restore_trashed(entries: Sequence[TrashedFile]) -> RestoreReport:
    """Put files (and empty folders) Dupster moved to the Trash back in place.

    Folders come back first, outermost first, so their files have a home. A
    file is left in the Trash and reported when it is no longer there, changed
    since, or something else now has its original name.
    """
    report = RestoreReport()
    folders = sorted((e for e in entries if e.is_dir), key=lambda e: len(_parts(e.original)))
    for entry in folders:
        if os.path.isdir(entry.original) and not os.path.islink(entry.original):
            report.restored_folders.append(entry.original)  # already back
            continue
        if os.path.lexists(entry.original):
            report.failed.append((entry.original, "Something else now has this name."))
            continue
        if not os.path.isdir(entry.location):
            report.failed.append((entry.original, "This folder is no longer in the Trash."))
            continue
        try:
            _move_back(entry.location, entry.original)
        except OSError as exc:
            report.failed.append((entry.original, str(exc) or exc.__class__.__name__))
            continue
        report.restored_folders.append(entry.original)
    for entry in entries:
        if entry.is_dir:
            continue
        problem = _still_ours(entry)
        if problem is None and os.path.lexists(entry.original):
            problem = "A file with this name is already there."
        if problem is None:
            try:
                _move_back(entry.location, entry.original)
            except OSError as exc:
                problem = str(exc) or exc.__class__.__name__
        if problem is None:
            report.restored.append(entry.original)
        else:
            report.failed.append((entry.original, problem))
    return report
