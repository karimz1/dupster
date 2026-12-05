"""The bridge between the QML screens and Dupster's core.

Scans and removals run on background threads; their results come back to the
UI thread through queued Qt signals, so the window never freezes.
"""

import asyncio
import contextlib
import os
import shutil
import subprocess
import sys
import threading
import time
from typing import Optional

from PySide6.QtCore import (
    Property,
    QDateTime,
    QFile,
    QObject,
    QSettings,
    QSize,
    QStandardPaths,
    QTimer,
    QUrl,
    Signal,
    Slot,
)
from PySide6.QtGui import QDesktopServices, QGuiApplication

from dupster import __version__
from dupster.application import removal_log
from dupster.application.cleanup import (
    TRASH_ACCESS_DENIED,
    CleanupReport,
    PurgeReport,
    RemovalMode,
    RestoreReport,
    TrashUnavailableError,
    UnsafePlanError,
    default_trash,
    execute_plan,
    plan_from_marks,
    purge_trashed,
    remove_empty_folders,
    restore_trashed,
)
from dupster.application.scanner import find_duplicates_detailed_async
from dupster.application.selection import FileInfo, KeepRule, marks_for_rule
from dupster.application.updates import REPO_URL
from dupster.domain.filetypes import FileKind, kind_filter
from dupster.domain.models import ScanCancelled
from dupster.infrastructure.filesystem import is_hidden, open_file
from dupster.ui.gui import ui_scale
from dupster.ui.gui.i18n import LANGUAGES, Language, resolve
from dupster.ui.gui.models import GroupModel, GuiFile, GuiGroup, file_url
from dupster.ui.gui.previews import image_dimensions, read_text, supports_text, thumb_url
from dupster.ui.gui.recent_store import RecentStore
from dupster.ui.gui.updater import Updater

MIN_SIZES = [0, 100 * 1024, 1024 * 1024, 10 * 1024 * 1024]
SCAN_KINDS = {
    "all": (),
    "image": (FileKind.IMAGE,),
    "video": (FileKind.VIDEO,),
    "audio": (FileKind.AUDIO,),
    "document": (FileKind.DOCUMENT,),
}
# Progress from worker threads is coalesced to this rate before it reaches QML.
PROGRESS_INTERVAL = 0.05
DEFAULT_RULE = KeepRule.OLDEST
DONATE_URL = "https://www.paypal.com/paypalme/KarimZouine972"
AUTHOR_URL = "https://www.karimzouine.com/"


def open_url(url: str) -> None:
    QDesktopServices.openUrl(QUrl(url))


def _windows_explorer() -> str | None:
    return shutil.which("explorer.exe") if sys.platform == "win32" else None


def open_system_trash() -> bool:
    """Open the Trash / Recycle Bin in the system file manager."""
    try:
        if sys.platform == "win32":
            explorer = _windows_explorer()
            if explorer is None:
                return False
            subprocess.Popen([explorer, "shell:RecycleBinFolder"])  # noqa: S603
            return True
        if sys.platform == "darwin":
            subprocess.Popen(["open", os.path.expanduser("~/.Trash")])  # noqa: S603,S607
            return True
        if shutil.which("gio"):
            subprocess.Popen(["gio", "open", "trash:///"])  # noqa: S603,S607
            return True
    except OSError:
        pass
    data_home = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.GenericDataLocation)
    trash = os.path.join(data_home, "Trash", "files")
    return os.path.isdir(trash) and open_file(trash)


def _qt_move_to_trash(path: str) -> Optional[str]:
    """Move to the Trash through Qt; return the new path inside the Trash, or None."""
    handle = QFile(path)
    if handle.moveToTrash():
        return handle.fileName()  # Qt points the QFile at its new home in the Trash
    return None


def qt_trash(path: str) -> Optional[str]:
    """Move `path` to the system Trash / Recycle Bin through Qt.

    Returns where the file ended up, so "Free up space now" can delete exactly
    this file later. On Linux Qt only uses the freedesktop Trash when the data
    folder (~/.local/share) already exists, so create it once before giving up;
    then fall back to send2trash when that is installed (location unknown).
    """
    location = _qt_move_to_trash(path)
    if location:
        return location
    data_home = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.GenericDataLocation)
    if data_home and not os.path.isdir(data_home):
        with contextlib.suppress(OSError):
            os.makedirs(data_home, exist_ok=True)
            location = _qt_move_to_trash(path)
            if location:
                return location
    fallback = default_trash()
    if fallback is not None:
        fallback(path)
        return None
    raise OSError("The system refused to move this file to the Trash.")


def _local_path(value: str) -> str:
    if value.startswith("file:"):
        return QUrl(value).toLocalFile()
    return os.path.expanduser(value)


def _combine_filters(kinds, hidden_root: Optional[str]):
    if hidden_root is None:
        return kinds
    if kinds is None:
        return lambda path: not is_hidden(path, hidden_root)
    return lambda path: kinds(path) and not is_hidden(path, hidden_root)


class ScanWorker(QObject):
    walked = Signal(int, int, str)
    compared = Signal(int, int, int)
    staged = Signal(int, str)
    finished = Signal(int, object)
    failed = Signal(int, str)
    cancelled = Signal(int)

    def __init__(
        self, generation: int, folder: str, min_size: int, kinds: tuple, skip_hidden: bool = True
    ):
        super().__init__()
        self.generation = generation
        self.folder = folder
        self.min_size = min_size
        self.include = _combine_filters(kind_filter(kinds), folder if skip_hidden else None)
        self.cancel = threading.Event()
        self._last = 0.0

    def start(self) -> None:
        threading.Thread(target=self._run, name="dupster-gui-scan", daemon=True).start()

    def _throttled(self, final: bool) -> bool:
        now = time.monotonic()
        if final or now - self._last >= PROGRESS_INTERVAL:
            self._last = now
            return True
        return False

    def _on_walk(self, found: int, directory: str) -> None:
        if self._throttled(False):
            self.walked.emit(self.generation, found, directory)

    def _on_progress(self, done: int, total: int) -> None:
        if self._throttled(done >= total):
            self.compared.emit(self.generation, done, total)

    def _run(self) -> None:
        try:
            dupes, stats, sizes = asyncio.run(
                find_duplicates_detailed_async(
                    self.folder,
                    self._on_progress,
                    min_size=self.min_size,
                    cancel=self.cancel,
                    walk_cb=self._on_walk,
                    include=self.include,
                )
            )
            self.staged.emit(self.generation, "prepare")
            groups = []
            for i, (digest, paths) in enumerate(sorted(dupes.items())):
                if self.cancel.is_set():
                    raise ScanCancelled()
                size = min((sizes.get(p, 0) for p in paths), default=0)
                files = []
                for p in sorted(paths):
                    info = FileInfo.from_path(p, size=sizes.get(p, size))
                    files.append(GuiFile(path=p, size=info.size, mtime=info.mtime))
                groups.append(GuiGroup(index=i + 1, digest=digest, size=size, files=files))
            self.finished.emit(self.generation, {"groups": groups, "stats": stats})
        except ScanCancelled:
            self.cancelled.emit(self.generation)
        except Exception as exc:  # noqa: BLE001 - surfaced to the user
            self.failed.emit(self.generation, str(exc) or exc.__class__.__name__)


class RemovalWorker(QObject):
    progressed = Signal(int, int)
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self, plan: list, trash, root: str = "", remove_empty: bool = False):
        super().__init__()
        self.plan = plan
        self.trash = trash
        self.root = root
        self.remove_empty = remove_empty

    def start(self) -> None:
        threading.Thread(target=self._run, name="dupster-gui-trash", daemon=True).start()

    def _run(self) -> None:
        try:
            report = execute_plan(
                self.plan,
                mode=RemovalMode.TRASH,
                trash=self.trash,
                on_progress=lambda d, t: self.progressed.emit(d, t),
            )
            if self.remove_empty and self.root and report.removed:
                remove_empty_folders(report.removed, self.root, trash=self.trash, report=report)
            self.finished.emit(report)
        except (UnsafePlanError, TrashUnavailableError) as exc:
            self.failed.emit(str(exc))
        except Exception as exc:  # noqa: BLE001
            self.failed.emit(str(exc) or exc.__class__.__name__)


class PurgeWorker(QObject):
    """Deletes, for good, exactly the files a removal just moved to the Trash."""

    progressed = Signal(int, int)
    finished = Signal(object)

    def __init__(self, entries: list):
        super().__init__()
        self.entries = entries

    def start(self) -> None:
        threading.Thread(target=self._run, name="dupster-gui-purge", daemon=True).start()

    def _run(self) -> None:
        report = purge_trashed(self.entries, on_progress=lambda d, t: self.progressed.emit(d, t))
        self.finished.emit(report)


class RestoreWorker(QObject):
    """Puts the files (and folders) a removal just trashed back in place."""

    finished = Signal(object)

    def __init__(self, entries: list):
        super().__init__()
        self.entries = entries

    def start(self) -> None:
        threading.Thread(target=self._run, name="dupster-gui-undo", daemon=True).start()

    def _run(self) -> None:
        self.finished.emit(restore_trashed(self.entries))


def _trash_readable(entries: list) -> bool:
    """Can Dupster see its files inside the Trash? (macOS may refuse without Full Disk Access.)"""
    for entry in entries[:3]:
        try:
            os.lstat(entry.location)
            return True
        except FileNotFoundError:
            continue
        except OSError:
            return False
    return False


def _default_recent_db(settings: QSettings) -> str:
    """Next to an .ini settings file (tests, portable use), else in the app data folder."""
    if settings.format() == QSettings.Format.IniFormat and settings.fileName():
        folder = os.path.dirname(settings.fileName())
    else:
        folder = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation)
    return os.path.join(folder, "recent.sqlite3")


class Controller(QObject):
    pageChanged = Signal()
    setupChanged = Signal()
    scanChanged = Signal()
    resultsChanged = Signal()
    selectionChanged = Signal()
    viewChanged = Signal()
    removalChanged = Signal()
    themeChanged = Signal()
    uiScaleChanged = Signal()
    languageChanged = Signal()
    stepsChanged = Signal()
    toast = Signal(str, str)
    # message, tone, and the slot name an "Undo" button in the toast should call
    toastAction = Signal(str, str, str)
    errorDetails = Signal(str, str)

    def __init__(
        self,
        folder: Optional[str] = None,
        settings: Optional[QSettings] = None,
        recent_db: Optional[str] = None,
    ):
        super().__init__()
        self._settings = settings or QSettings()
        self._page = "start"
        self._folder = os.path.abspath(os.path.expanduser(folder)) if folder else ""
        self._kind = "all"
        self._min_size_index = 0
        self._skip_hidden = True
        self._theme = str(self._settings.value("theme", "system"))
        self._ui_scale = ui_scale.saved_scale(self._settings)
        self.engine = None  # set by create_engine, so a language switch can retranslate QML
        self._language = str(self._settings.value("language", "system"))
        self._lang = Language(self)
        self._lang.apply(resolve(self._language))
        self._recent_store = RecentStore(recent_db or _default_recent_db(self._settings))
        self._recent_undo: list = []
        legacy = self._settings.value("recentFolders", [])
        if legacy and not self._recent_store.entries():
            self._recent_store.import_paths([legacy] if isinstance(legacy, str) else list(legacy))
            self._settings.remove("recentFolders")
        # scan
        self._generation = 0
        self._worker: Optional[ScanWorker] = None
        self._stage = "walk"
        self._files_found = 0
        self._current_dir = ""
        self._done = 0
        self._total = 0
        self._started = 0.0
        self._elapsed = 0.0
        self._clock = QTimer(self)
        self._clock.setInterval(250)
        self._clock.timeout.connect(self._tick)
        # results
        self._marked: set = set()
        self._model = GroupModel(self._marked, self)
        self._model.date_fn = self._format_date
        self._files_seen = 0
        self._scan_seconds = 0.0
        self._filter_text = ""
        self._filter_kind = "all"
        self._filter_extensions: frozenset[str] | None = None
        self._sort = "size"
        self._view = "list"
        self._current_group = 0
        self._current_path = ""
        self._rule = DEFAULT_RULE.value
        # removal
        self._removal: Optional[RemovalWorker] = None
        self._removing = False
        self._removal_done = 0
        self._removal_total = 0
        self._report: Optional[CleanupReport] = None
        self._trashed: list = []  # TrashedFile entries "Free up space now" may delete
        self._can_purge = False
        self._purge: Optional[PurgeReport] = None
        self._purger: Optional[PurgeWorker] = None
        self._purging = False
        self._restorer: Optional[RestoreWorker] = None
        self._restoring = False
        self._restore: Optional[RestoreReport] = None
        self._log: list = []  # removal_log.RemovedEntry for the last cleanup
        self.trash_fn = qt_trash
        # Hooks the tests replace so nothing leaves the test process.
        self.open_url = open_url
        self.open_trash_fn = open_system_trash
        self._updater = Updater(self._settings, lambda url: self.open_url(url), parent=self)
        self._updater.message.connect(self.toast)
        self._updater.errorDetails.connect(self.errorDetails)
        # step navigation: the options the shown results were found with
        self._scanned_setup: Optional[tuple] = None
        self._pending_setup: Optional[tuple] = None
        for signal in (
            self.pageChanged,
            self.setupChanged,
            self.resultsChanged,
            self.removalChanged,
            self.languageChanged,
        ):
            signal.connect(self.stepsChanged)

    # ------------------------------------------------------------------ page
    @Property(str, notify=pageChanged)
    def page(self) -> str:
        return self._page

    def _set_page(self, page: str) -> None:
        if page != self._page:
            self._page = page
            self.pageChanged.emit()

    # ---------------------------------------------------------------- window
    @Property(bool, constant=True)
    def startMaximized(self) -> bool:  # noqa: N802
        """Open maximized unless the user last closed the window restored."""
        value = self._settings.value("window/maximized", True)
        return value not in (False, "false", "0", 0)

    @Property(QSize, constant=True)
    def windowSize(self) -> QSize:  # noqa: N802
        """The restored (not maximized) size the user last had."""
        try:
            w = int(self._settings.value("window/width", 1440))
            h = int(self._settings.value("window/height", 900))
        except (TypeError, ValueError):
            w, h = 1440, 900
        return QSize(max(800, min(w, 10000)), max(480, min(h, 10000)))

    @Slot(bool, int, int)
    def rememberWindow(self, maximized: bool, width: int, height: int) -> None:  # noqa: N802
        self._settings.setValue("window/maximized", bool(maximized))
        if not maximized and width >= 800 and height >= 480:
            self._settings.setValue("window/width", int(width))
            self._settings.setValue("window/height", int(height))

    # ------------------------------------------------------- step navigation
    def _setup(self) -> tuple:
        return (self._folder, self._kind, self._min_size_index, self._skip_hidden)

    def _busy(self) -> bool:
        return self._removing or self._purging

    @Property(bool, notify=stepsChanged)
    def hasResults(self) -> bool:  # noqa: N802
        return self._scanned_setup is not None

    @Property(bool, notify=stepsChanged)
    def resultsCurrent(self) -> bool:  # noqa: N802
        """The shown results were found with the folder and options set now."""
        return self._scanned_setup is not None and self._scanned_setup == self._setup()

    @Property("QVariantMap", notify=stepsChanged)
    def reachableSteps(self) -> dict:  # noqa: N802
        """Which steps of the header stepper can be clicked right now."""
        busy = self._busy()
        page = self._page
        folder_ok = bool(self._folder) and os.path.isdir(self._folder)
        results = self.resultsCurrent and not busy
        return {
            "start": page != "start" and not busy,
            "scan": page != "scan" and folder_ok and not busy,
            "results": page != "results" and results,
            "done": page != "done" and results and self._report is not None,
        }

    @Slot(str)
    def goToStep(self, step: str) -> None:  # noqa: N802
        if not self.reachableSteps.get(step):
            return
        if step == "scan":
            self.startScan()
            return
        if self._worker is not None:
            self._cancel_worker()
            self._clock.stop()
        if step == "start":
            self.setupChanged.emit()
        self._set_page(step)

    @Property("QVariantMap", notify=stepsChanged)
    def appliedSetup(self) -> dict:  # noqa: N802
        """Folder and options of the scan behind the shown results."""
        if self._scanned_setup is None:
            return {}
        folder, kind, min_size, skip_hidden = self._scanned_setup
        return {
            "folder": folder,
            "folderName": os.path.basename(folder.rstrip(os.sep)) or folder,
            "folderDisplay": self.prettyPath(folder),
            "kind": kind,
            "minSizeIndex": min_size,
            "skipHidden": skip_hidden,
        }

    @Property(bool, notify=resultsChanged)
    def selectionEdited(self) -> bool:  # noqa: N802
        """A new scan would discard manual marks or ignored groups."""
        return (bool(self._marked) and self._rule == "") or any(
            group.ignored for group in self._model.groups
        )

    @Slot(str, int, bool)
    def rescanWith(self, kind: str, min_size_index: int, skip_hidden: bool) -> None:  # noqa: N802
        """Scan the same folder again with changed options."""
        if kind in SCAN_KINDS:
            self._kind = kind
        if 0 <= min_size_index < len(MIN_SIZES):
            self._min_size_index = min_size_index
        self._skip_hidden = bool(skip_hidden)
        self.setupChanged.emit()
        self.startScan()

    # ----------------------------------------------------------------- about
    @Property(str, constant=True)
    def appVersion(self) -> str:  # noqa: N802
        return __version__

    @Property(str, constant=True)
    def repoUrl(self) -> str:  # noqa: N802
        return REPO_URL

    @Property(str, constant=True)
    def donateUrl(self) -> str:  # noqa: N802
        return DONATE_URL

    @Property(str, constant=True)
    def authorUrl(self) -> str:  # noqa: N802
        return AUTHOR_URL

    @Property(QObject, constant=True)
    def updater(self) -> Updater:
        return self._updater

    @Property(str, notify=languageChanged)
    def trashName(self) -> str:  # noqa: N802
        if sys.platform == "win32":
            return self.tr("Recycle Bin")
        if sys.platform == "darwin":
            return self.tr("Trash", "macOS Finder")
        return self.tr("Trash", "Linux desktop")

    @Property(bool, constant=True)
    def canOpenRecycleBin(self) -> bool:  # noqa: N802
        return _windows_explorer() is not None

    # -------------------------------------------------------------- language
    @Property(str, notify=languageChanged)
    def language(self) -> str:
        """The user's choice: "system" or a language code."""
        return self._language

    @Property(str, notify=languageChanged)
    def languageCode(self) -> str:  # noqa: N802
        return self._lang.code

    @Property("QVariantList", notify=languageChanged)
    def languages(self) -> list:
        items = [{"value": "system", "label": self.tr("Match system")}]
        return items + [{"value": code, "label": label} for code, label in LANGUAGES]

    @Slot(str)
    def setLanguage(self, choice: str) -> None:  # noqa: N802
        if choice != "system" and choice not in {c for c, _ in LANGUAGES}:
            return
        self._language = choice
        self._settings.setValue("language", choice)
        self._lang.apply(resolve(choice))
        if self.engine is not None:
            self.engine.retranslate()
        self._model.refresh_all()
        for signal in (
            self.languageChanged,
            self.setupChanged,
            self.scanChanged,
            self.resultsChanged,
            self.selectionChanged,
            self.viewChanged,
            self.removalChanged,
        ):
            signal.emit()
        self._updater.changed.emit()

    def _format_date(self, ts: float) -> str:
        # Translators: a QDateTime format, e.g. "d. MMM yyyy · HH:mm" in German.
        return self._lang.datetime(ts, self.tr("MMM d, yyyy · HH:mm"))

    @Slot(float, result=str)
    def formatWhen(self, ts: float) -> str:  # noqa: N802
        """ "Today, 14:02", "Yesterday, 09:10" or a date, for the recent list."""
        if not ts:
            return ""
        then = QDateTime.fromSecsSinceEpoch(int(ts))
        days = then.date().daysTo(QDateTime.currentDateTime().date())
        clock = self._lang.locale.toString(then.time(), "HH:mm")
        if days == 0:
            return self.tr("Today, %1").replace("%1", clock)
        if days == 1:
            return self.tr("Yesterday, %1").replace("%1", clock)
        return self._lang.datetime(ts, self.tr("MMM d, yyyy"))

    @Slot()
    def openRepo(self) -> None:  # noqa: N802
        self.open_url(REPO_URL)

    @Slot()
    def openIssues(self) -> None:  # noqa: N802
        self.open_url(f"{REPO_URL}/issues")

    @Slot()
    def openDonate(self) -> None:  # noqa: N802
        self.open_url(DONATE_URL)

    @Slot()
    def openAuthor(self) -> None:  # noqa: N802
        self.open_url(AUTHOR_URL)

    @Slot()
    def openTrash(self) -> None:  # noqa: N802
        if not self.open_trash_fn():
            self.toast.emit(
                self.tr("The %1 could not be opened.").replace("%1", self.trashName), "error"
            )

    # ----------------------------------------------------------------- theme
    @Property(str, notify=themeChanged)
    def themeMode(self) -> str:  # noqa: N802
        return self._theme

    @Slot(str)
    def setThemeMode(self, mode: str) -> None:  # noqa: N802
        if mode in ("system", "light", "dark") and mode != self._theme:
            self._theme = mode
            self._settings.setValue("theme", mode)
            self.themeChanged.emit()

    @Property(int, notify=uiScaleChanged)
    def uiScale(self) -> int:  # noqa: N802
        return self._ui_scale

    @Property("QVariantList", constant=True)
    def uiScaleOptions(self) -> list:  # noqa: N802
        return list(ui_scale.OPTIONS)

    @Slot(int)
    def setUiScale(self, scale: int) -> None:  # noqa: N802
        if scale in ui_scale.OPTIONS and scale != self._ui_scale:
            self._ui_scale = scale
            self._settings.setValue(ui_scale.SETTING, scale)
            self._settings.sync()
            self.uiScaleChanged.emit()

    # ----------------------------------------------------------------- setup
    @Property(str, notify=setupChanged)
    def folder(self) -> str:
        return self._folder

    @Property(str, notify=setupChanged)
    def folderName(self) -> str:  # noqa: N802
        return os.path.basename(self._folder.rstrip(os.sep)) or self._folder

    @Property(str, notify=setupChanged)
    def folderDisplay(self) -> str:  # noqa: N802
        return self.prettyPath(self._folder)

    @Property(str, notify=setupChanged)
    def scanKind(self) -> str:  # noqa: N802
        return self._kind

    @Property(int, notify=setupChanged)
    def minSizeIndex(self) -> int:  # noqa: N802
        return self._min_size_index

    @Property(bool, notify=setupChanged)
    def skipHidden(self) -> bool:  # noqa: N802
        return self._skip_hidden

    @Slot(bool)
    def setSkipHidden(self, value: bool) -> None:  # noqa: N802
        self._skip_hidden = bool(value)
        self.setupChanged.emit()

    @Property("QVariantList", notify=setupChanged)
    def recentFolders(self) -> list:  # noqa: N802
        out = []
        for entry in self._recent_store.entries():
            out.append(
                {
                    "path": entry.path,
                    "name": os.path.basename(entry.path.rstrip("/\\")) or entry.path,
                    "display": self.prettyPath(entry.path),
                    "exists": entry.exists,
                    "when": self.formatWhen(entry.last_used),
                }
            )
        return out

    @Slot(str)
    def removeRecent(self, path: str) -> None:  # noqa: N802
        self._recent_store.remove(path)
        self.setupChanged.emit()

    @Slot()
    def clearRecent(self) -> None:  # noqa: N802
        self._recent_undo = self._recent_store.clear()
        self.setupChanged.emit()
        if self._recent_undo:
            self.toastAction.emit(self.tr("Recent folders cleared."), "info", "undoClearRecent")

    @Slot()
    def undoClearRecent(self) -> None:  # noqa: N802
        if self._recent_undo:
            self._recent_store.restore(self._recent_undo)
            self._recent_undo = []
            self.setupChanged.emit()

    @Property("QVariantList", notify=languageChanged)
    def quickPlaces(self) -> list:  # noqa: N802
        places = [
            (self.tr("Pictures"), QStandardPaths.StandardLocation.PicturesLocation, "image"),
            (self.tr("Downloads"), QStandardPaths.StandardLocation.DownloadLocation, "download"),
            (self.tr("Documents"), QStandardPaths.StandardLocation.DocumentsLocation, "file-text"),
            (self.tr("Desktop"), QStandardPaths.StandardLocation.DesktopLocation, "monitor"),
            (self.tr("Home"), QStandardPaths.StandardLocation.HomeLocation, "house"),
        ]
        out = []
        for name, location, icon in places:
            path = QStandardPaths.writableLocation(location)
            if path and os.path.isdir(path) and all(p["path"] != path for p in out):
                out.append({"name": name, "path": path, "icon": icon})
        return out

    def _remember(self, folder: str) -> None:
        self._recent_store.add(folder)

    @Slot(str)
    def chooseFolder(self, value: str) -> None:  # noqa: N802
        path = _local_path(value)
        if os.path.isfile(path):
            path = os.path.dirname(path)
        if not os.path.isdir(path):
            self.toast.emit(self.tr("That folder could not be opened."), "error")
            return
        self._folder = os.path.abspath(path)
        self.setupChanged.emit()

    @Slot(str)
    def setScanKind(self, kind: str) -> None:  # noqa: N802
        if kind in SCAN_KINDS:
            self._kind = kind
            self.setupChanged.emit()

    @Slot(int)
    def setMinSizeIndex(self, index: int) -> None:  # noqa: N802
        if 0 <= index < len(MIN_SIZES):
            self._min_size_index = index
            self.setupChanged.emit()

    # ------------------------------------------------------------------ scan
    @Slot()
    def startScan(self) -> None:  # noqa: N802
        if not self._folder or not os.path.isdir(self._folder):
            self.toast.emit(self.tr("Choose a folder to scan first."), "error")
            return
        self._cancel_worker()
        self._remember(self._folder)
        self._pending_setup = self._setup()
        self._generation += 1
        self._stage, self._files_found, self._current_dir = "walk", 0, self._folder
        self._done = self._total = 0
        self._started = time.monotonic()
        self._elapsed = 0.0
        worker = ScanWorker(
            self._generation,
            self._folder,
            MIN_SIZES[self._min_size_index],
            SCAN_KINDS[self._kind],
            self._skip_hidden,
        )
        worker.walked.connect(self._on_walked)
        worker.compared.connect(self._on_compared)
        worker.staged.connect(self._on_staged)
        worker.finished.connect(self._on_finished)
        worker.failed.connect(self._on_failed)
        worker.cancelled.connect(self._on_cancelled)
        self._worker = worker
        self._clock.start()
        self.setupChanged.emit()
        self.scanChanged.emit()
        self._set_page("scan")
        worker.start()

    @Slot()
    def cancelScan(self) -> None:  # noqa: N802
        self._cancel_worker()
        self._clock.stop()
        self._set_page("start")

    def _cancel_worker(self) -> None:
        if self._worker is not None:
            self._worker.cancel.set()
            self._worker = None

    def shutdown(self) -> None:
        self._cancel_worker()

    def _tick(self) -> None:
        self._elapsed = time.monotonic() - self._started
        self.scanChanged.emit()

    @Slot(int, int, str)
    def _on_walked(self, generation: int, found: int, directory: str) -> None:
        if generation == self._generation:
            self._files_found, self._current_dir = found, directory
            self.scanChanged.emit()

    @Slot(int, int, int)
    def _on_compared(self, generation: int, done: int, total: int) -> None:
        if generation == self._generation:
            self._stage, self._done, self._total = "compare", done, total
            self._files_found = max(self._files_found, total)
            self.scanChanged.emit()

    @Slot(int, str)
    def _on_staged(self, generation: int, stage: str) -> None:
        if generation == self._generation:
            self._stage = stage
            self.scanChanged.emit()

    @Slot(int, object)
    def _on_finished(self, generation: int, payload: dict) -> None:
        if generation != self._generation:
            return
        self._worker = None
        self._clock.stop()
        stats = payload["stats"]
        self._files_seen = stats.files_seen
        self._scan_seconds = stats.elapsed
        self._scanned_setup = self._pending_setup
        self._report, self._purge = None, None
        self.load_groups(payload["groups"])
        self.removalChanged.emit()
        self._set_page("results")

    @Slot(int, str)
    def _on_failed(self, generation: int, message: str) -> None:
        if generation == self._generation:
            self._worker = None
            self._clock.stop()
            self._set_page("start")
            self.errorDetails.emit(self.tr("The scan stopped."), message)

    @Slot(int)
    def _on_cancelled(self, generation: int) -> None:
        if generation == self._generation:
            self._clock.stop()

    @Property(str, notify=scanChanged)
    def scanStage(self) -> str:  # noqa: N802
        return self._stage

    @Property(int, notify=scanChanged)
    def filesFound(self) -> int:  # noqa: N802
        return self._files_found

    @Property(str, notify=scanChanged)
    def currentDir(self) -> str:  # noqa: N802
        return self.prettyPath(self._current_dir)

    @Property(float, notify=scanChanged)
    def scanProgress(self) -> float:  # noqa: N802
        if self._stage == "prepare":
            return 1.0
        return self._done / self._total if self._stage == "compare" and self._total else 0.0

    @Property(int, notify=scanChanged)
    def comparedFiles(self) -> int:  # noqa: N802
        return self._done

    @Property(int, notify=scanChanged)
    def totalFiles(self) -> int:  # noqa: N802
        return self._total

    @Property(str, notify=scanChanged)
    def elapsedText(self) -> str:  # noqa: N802
        seconds = int(self._elapsed)
        return f"{seconds // 60}:{seconds % 60:02d}"

    # --------------------------------------------------------------- results
    def load_groups(self, groups: list) -> None:
        self._marked.clear()
        self._filter_text = ""
        self._filter_kind = self._scanned_setup[1] if self._scanned_setup else "all"
        self._filter_extensions = None
        self._model.set_filter("", self._filter_kind)
        self._model.set_groups(groups)
        self._rule = DEFAULT_RULE.value
        self._apply_rule(DEFAULT_RULE)
        visible = self._model.visible
        self._current_group = visible[0].index if visible else 0
        self._current_path = visible[0].files[0].path if visible else ""
        self.resultsChanged.emit()
        self.viewChanged.emit()
        self.selectionChanged.emit()

    @Property(QObject, constant=True)
    def groups(self) -> GroupModel:
        return self._model

    @Property(int, notify=resultsChanged)
    def groupCount(self) -> int:  # noqa: N802
        return len(self._model.groups)

    @Property(int, notify=resultsChanged)
    def visibleGroupCount(self) -> int:  # noqa: N802
        return len(self._model.visible)

    @Property(int, notify=resultsChanged)
    def duplicateFileCount(self) -> int:  # noqa: N802
        return sum(len(g.files) - 1 for g in self._model.groups)

    @Property(float, notify=resultsChanged)
    def reclaimableBytes(self) -> float:  # noqa: N802
        return float(sum(g.reclaimable for g in self._model.groups))

    @Property(int, notify=resultsChanged)
    def filesScanned(self) -> int:  # noqa: N802
        return self._files_seen

    @Property(str, notify=resultsChanged)
    def scanDurationText(self) -> str:  # noqa: N802
        return self.tr("%1 s", "seconds").replace("%1", self._lang.number(self._scan_seconds))

    @Property(int, notify=resultsChanged)
    def markedCount(self) -> int:  # noqa: N802
        if self._filter_extensions is None:
            return len(self._marked)
        return sum(1 for path in self._marked if self._model.can_mark(path))

    @Property(float, notify=resultsChanged)
    def markedBytes(self) -> float:  # noqa: N802
        return float(sum(g.size for g, _ in self._marked_files()))

    @Property("QVariantMap", notify=resultsChanged)
    def kindCounts(self) -> dict:  # noqa: N802
        return self._model.kind_counts()

    @Property(str, notify=resultsChanged)
    def activeRule(self) -> str:  # noqa: N802
        return self._rule

    @Property(str, notify=viewChanged)
    def viewMode(self) -> str:  # noqa: N802
        return self._view

    @Slot(str)
    def setViewMode(self, mode: str) -> None:  # noqa: N802
        if mode in ("list", "grid", "compare") and mode != self._view:
            self._view = mode
            self.viewChanged.emit()

    @Property(str, notify=viewChanged)
    def filterText(self) -> str:  # noqa: N802
        return self._filter_text

    @Property(str, notify=viewChanged)
    def filterKind(self) -> str:  # noqa: N802
        return self._filter_kind if self._filter_extensions is None else "custom"

    @Property("QStringList", notify=viewChanged)
    def filterExtensions(self) -> list[str]:  # noqa: N802
        if self._filter_extensions is None:
            return self._model.extensions
        return sorted(self._filter_extensions.intersection(self._model.extensions))

    @Property(str, notify=viewChanged)
    def sortMode(self) -> str:  # noqa: N802
        return self._sort

    @Slot(str)
    def setFilterText(self, text: str) -> None:  # noqa: N802
        self._filter_text = text
        self._refilter()

    @Slot(str)
    def setFilterKind(self, kind: str) -> None:  # noqa: N802
        self._filter_kind = kind
        self._filter_extensions = None
        self._refilter()

    @Slot(str)
    def toggleFilterExtension(self, extension: str) -> None:  # noqa: N802
        available = frozenset(self._model.extensions)
        if extension not in available:
            return
        selected = frozenset(self.filterExtensions) ^ {extension}
        self._filter_extensions = None if selected == available else selected
        self._refilter()

    @Slot()
    def toggleAllFilterExtensions(self) -> None:  # noqa: N802
        all_selected = len(self.filterExtensions) == len(self._model.extensions)
        self._filter_extensions = frozenset() if all_selected else None
        self._refilter()

    @Slot(str)
    def setSortMode(self, sort: str) -> None:  # noqa: N802
        self._sort = sort
        self._model.set_sort(sort)
        self.viewChanged.emit()
        self.selectionChanged.emit()

    def _refilter(self) -> None:
        self._model.set_filter(self._filter_text, self._filter_kind, self._filter_extensions)
        if not self._model.can_mark(self._current_path):
            self._current_path = ""
        self._sync_visible_selection()
        self.viewChanged.emit()
        self.resultsChanged.emit()
        self.selectionChanged.emit()

    def _sync_visible_selection(self) -> None:
        visible = self._model.visible
        if not visible:
            self._current_group, self._current_path = 0, ""
            return
        group = next((g for g in visible if g.index == self._current_group), visible[0])
        self._current_group = group.index
        if all(f.path != self._current_path for f in group.files):
            file = next((f for f in group.files if self._model.can_mark(f.path)), group.files[0])
            self._current_path = file.path

    # marks -------------------------------------------------------------------
    def _group(self, index: int) -> Optional[GuiGroup]:
        for g in self._model.groups:
            if g.index == index:
                return g
        return None

    def _group_of(self, path: str) -> Optional[GuiGroup]:
        for g in self._model.groups:
            if any(f.path == path for f in g.files):
                return g
        return None

    def _marks_changed(self, group: Optional[GuiGroup] = None) -> None:
        if group is None:
            self._model.refresh_all()
        else:
            self._model.refresh_group(group.index)
        self.resultsChanged.emit()
        self.selectionChanged.emit()

    @Slot(int)
    def toggleGroupCollapsed(self, index: int) -> None:  # noqa: N802
        group = self._group(index)
        if group is not None:
            self._model.set_group_collapsed(group, not group.collapsed)

    @Slot()
    def toggleVisibleGroupsCollapsed(self) -> None:  # noqa: N802
        self._model.toggle_visible_collapsed()

    @Slot(int)
    def toggleGroupIgnored(self, index: int) -> None:  # noqa: N802
        group = self._group(index)
        if group is None or self._removing:
            return
        group.ignored = not group.ignored
        if group.ignored:
            self._marked.difference_update(f.path for f in group.files)
        self._model.set_group_collapsed(group, group.ignored)
        self._marks_changed(group)

    @Slot(str)
    def toggleMark(self, path: str) -> None:  # noqa: N802
        group = self._group_of(path)
        if group is None or group.ignored or not self._model.can_mark(path):
            return
        if path in self._marked:
            self._marked.discard(path)
        else:
            unmarked = [f for f in group.files if f.path not in self._marked]
            if len(unmarked) <= 1:
                self.toast.emit(self.tr("At least one copy of every file is always kept."), "info")
                return
            self._marked.add(path)
        self._rule = ""
        self._marks_changed(group)

    @Slot(str)
    def keepOnly(self, path: str) -> None:  # noqa: N802
        group = self._group_of(path)
        if group is None or group.ignored or not self._model.can_mark(path):
            return
        for f in group.files:
            if f.path == path:
                self._marked.discard(f.path)
            elif self._model.can_mark(f.path):
                self._marked.add(f.path)
        self._rule = ""
        self._marks_changed(group)

    @Slot(int)
    def keepAllInGroup(self, index: int) -> None:  # noqa: N802
        group = self._group(index)
        if group is None:
            return
        for f in group.files:
            if self._model.can_mark(f.path):
                self._marked.discard(f.path)
        self._rule = ""
        self._marks_changed(group)

    def _apply_rule(self, rule: KeepRule) -> None:
        infos = [
            [FileInfo(f.path, f.size, f.mtime) for f in g.files]
            for g in self._model.groups
            if not g.ignored
        ]
        self._marked.clear()
        self._marked.update(marks_for_rule(infos, rule))

    @Slot(str)
    def applyRule(self, rule: str) -> None:  # noqa: N802
        if rule == "none":
            self._marked.clear()
            self._rule = "none"
        else:
            try:
                parsed = KeepRule(rule)
            except ValueError:
                return
            self._apply_rule(parsed)
            self._rule = parsed.value
        self._marks_changed()

    # selection -------------------------------------------------------------
    @Property(int, notify=selectionChanged)
    def currentGroup(self) -> int:  # noqa: N802
        return self._current_group

    @Property(int, notify=selectionChanged)
    def currentRow(self) -> int:  # noqa: N802
        for row, g in enumerate(self._model.visible):
            if g.index == self._current_group:
                return row
        return -1

    @Property(str, notify=selectionChanged)
    def currentPath(self) -> str:  # noqa: N802
        return self._current_path

    @Property("QVariantList", notify=selectionChanged)
    def currentFiles(self) -> list:  # noqa: N802
        group = self._group(self._current_group)
        return self._model.file_dicts(group) if group else []

    @Property("QVariantMap", notify=selectionChanged)
    def currentGroupInfo(self) -> dict:  # noqa: N802
        group = self._group(self._current_group)
        if group is None:
            return {}
        return {
            "index": group.index,
            "row": self.currentRow,
            "count": len(group.files),
            "size": float(group.size),
            "reclaimable": float(group.reclaimable),
            "kind": group.kind.value,
            "title": group.title,
            "digest": group.digest.split("#", 1)[0],
            "ignored": group.ignored,
        }

    @Property("QVariantMap", notify=selectionChanged)
    def preview(self) -> dict:
        group = self._group_of(self._current_path) if self._current_path else None
        if group is None:
            return {}
        f = next(x for x in group.files if x.path == self._current_path)
        info = {
            "path": f.path,
            "name": f.name,
            "folder": self.prettyPath(f.folder),
            "url": thumb_url(f.path) if f.preview == "image" else "",
            "fileUrl": file_url(f.path),
            "previewKind": f.preview,
            "size": float(f.size),
            "modified": self._format_date(f.mtime),
            "kind": group.kind.value,
            "isImage": f.preview == "image",
            "marked": self._model.is_marked(f.path),
            "canMark": not group.ignored and self._model.can_mark(f.path),
            "copies": len(group.files),
            "dimensions": "",
        }
        if info["isImage"]:
            info["dimensions"] = image_dimensions(f.path)
        return info

    @Slot(str, result="QVariantMap")
    def textPreview(self, path: str) -> dict:  # noqa: N802
        """The start of a text file for the side-by-side text view ({} if not text)."""
        if not supports_text(path):
            return {}
        return read_text(path) or {}

    @Slot(str)
    def copyText(self, text: str) -> None:  # noqa: N802
        QGuiApplication.clipboard().setText(text)
        self.toast.emit(self.tr("Copied to the clipboard."), "success")

    @Slot(int)
    def selectGroup(self, index: int) -> None:  # noqa: N802
        group = self._group(index)
        if group is None:
            return
        self._current_group = index
        if all(f.path != self._current_path for f in group.files):
            self._current_path = group.files[0].path
        self.selectionChanged.emit()

    @Slot(int)
    def selectRow(self, row: int) -> None:  # noqa: N802
        visible = self._model.visible
        if 0 <= row < len(visible):
            self.selectGroup(visible[row].index)

    @Slot(int)
    def stepGroup(self, delta: int) -> None:  # noqa: N802
        row = self.currentRow
        if row >= 0:
            self.selectRow(max(0, min(len(self._model.visible) - 1, row + delta)))

    @Slot(str)
    def selectFile(self, path: str) -> None:  # noqa: N802
        group = self._group_of(path)
        if group is None:
            return
        self._current_group = group.index
        self._current_path = path
        self.selectionChanged.emit()

    @Slot(str)
    def openFile(self, path: str) -> None:  # noqa: N802
        if not open_file(path):
            self.toast.emit(self.tr("No app could open this file."), "error")

    @Slot(str)
    def revealFile(self, path: str) -> None:  # noqa: N802
        if not open_file(os.path.dirname(path)):
            self.toast.emit(self.tr("The folder could not be opened."), "error")

    # --------------------------------------------------------------- removal
    def _marked_files(self):
        for g in self._model.groups:
            for f in g.files:
                if self._model.is_marked(f.path):
                    yield g, f

    def _plan(self) -> list:
        marked = self._marked
        if self._filter_extensions is not None:
            marked = {path for path in marked if self._model.can_mark(path)}
        return plan_from_marks(
            (
                (g.index, [f.path for f in g.files], g.size)
                for g in self._model.groups
                if not g.ignored
            ),
            marked,
        )

    @Property("QVariantList", notify=resultsChanged)
    def markedPreview(self) -> list:  # noqa: N802
        out = []
        for _, f in self._marked_files():
            out.append({"name": f.name, "folder": self.prettyPath(f.folder)})
            if len(out) >= 4:
                break
        return out

    @Property(bool, notify=removalChanged)
    def removing(self) -> bool:
        return self._removing

    @Property(float, notify=removalChanged)
    def removalProgress(self) -> float:  # noqa: N802
        return self._removal_done / self._removal_total if self._removal_total else 0.0

    @Property(bool, notify=setupChanged)
    def removeEmptyFolders(self) -> bool:  # noqa: N802
        return self._settings.value("removeEmptyFolders", False) in (True, "true", "1", 1)

    @Slot(bool)
    def setRemoveEmptyFolders(self, value: bool) -> None:  # noqa: N802
        self._settings.setValue("removeEmptyFolders", bool(value))
        self.setupChanged.emit()

    @Slot()
    def removeMarked(self) -> None:  # noqa: N802
        plan = self._plan()
        if not plan or self._removing or self._restoring:
            return
        self._removing = True
        self._removal_done, self._removal_total = 0, sum(len(i.remove) for i in plan)
        digests = {g.index: g.digest for g in self._model.groups}
        self._planned = {
            path: (
                item.expected_size,
                item.keep[0] if item.keep else "",
                digests.get(item.group, ""),
            )
            for item in plan
            for path in item.remove
        }
        root = self._scanned_setup[0] if self._scanned_setup else self._folder
        worker = RemovalWorker(plan, self.trash_fn, root, self.removeEmptyFolders)
        worker.progressed.connect(self._on_removal_progress)
        worker.finished.connect(self._on_removal_finished)
        worker.failed.connect(self._on_removal_failed)
        self._removal = worker
        self.removalChanged.emit()
        worker.start()

    @Slot(int, int)
    def _on_removal_progress(self, done: int, total: int) -> None:
        self._removal_done, self._removal_total = done, total
        self.removalChanged.emit()

    @Slot(object)
    def _on_removal_finished(self, report: CleanupReport) -> None:
        self._removal = None
        self._report = report
        self._purge = None
        self._restore = None
        self._trashed = list(report.trashed)
        self._can_purge = bool(self._trashed) and _trash_readable(self._trashed)
        now = time.time()
        planned = getattr(self, "_planned", {})
        self._log = [
            removal_log.RemovedEntry(
                path, *planned.get(path, (0, "", "")), time=now, action="trash"
            )
            for path in report.removed
        ] + [
            removal_log.RemovedEntry(folder, 0, "", "", time=now, action="trash", kind="folder")
            for folder in report.removed_folders
        ]
        self._write_history(self._log)
        if not report.dry_run:
            removed = set(report.removed)
            self._marked.difference_update(removed)
            self._model.drop_paths(removed)
            self._sync_visible_selection()
            self.viewChanged.emit()
            self.resultsChanged.emit()
            self.selectionChanged.emit()
        self._set_page("done")
        self._removing = False
        self.removalChanged.emit()

    @Slot(str)
    def _on_removal_failed(self, message: str) -> None:
        self._removing = False
        self._removal = None
        self.removalChanged.emit()
        self.errorDetails.emit(self.tr("File removal stopped."), message)

    @Property("QVariantMap", notify=removalChanged)
    def lastReport(self) -> dict:  # noqa: N802
        r = self._report
        if r is None:
            return {}
        restore = self._restore
        return {
            "removed": r.removed_count,
            "folders": len(r.removed_folders),
            "undone": restore is not None,
            "restoredCount": len(restore.restored) if restore else 0,
            "restoredFolders": len(restore.restored_folders) if restore else 0,
            "restoreFailed": [
                {"name": os.path.basename(p.rstrip(os.sep)), "reason": self._trash_reason(why)}
                for p, why in (restore.failed if restore else [])[:20]
            ],
            "restoreFailedCount": len(restore.failed) if restore else 0,
            "bytes": float(r.bytes_reclaimed),
            "failedCount": len(r.failed),
            "purged": self._purge is not None,
            "purgedBytes": float(self._purge.bytes_freed) if self._purge else 0.0,
            "purgedCount": len(self._purge.removed) if self._purge else 0,
            "purgedFolders": len(self._purge.removed_folders) if self._purge else 0,
            "purgeFailedCount": len(self._purge.failed) if self._purge else 0,
            "purgeFailedFolderCount": self._purge.failed_folder_count if self._purge else 0,
        }

    @Slot(result="QVariantList")
    def cleanupProblems(self) -> list[dict]:  # noqa: N802
        stages = (
            (True, self._purge.failed if self._purge else []),
            (False, self._report.failed if self._report else []),
        )
        return [
            {
                "purge": purge,
                "name": os.path.basename(path),
                "folder": self.prettyPath(os.path.dirname(path)),
                "reason": self._trash_reason(reason) if purge else reason,
            }
            for purge, failures in stages
            for path, reason in failures
        ]

    # ------------------------------------------------------ free up space
    @Property(bool, notify=removalChanged)
    def canFreeUpSpace(self) -> bool:  # noqa: N802
        """True when the files just trashed can be found again and deleted for good."""
        return (
            self._can_purge
            and bool(self._trashed)
            and self._purge is None
            and self._restore is None
            and not self._restoring
        )

    @Property(int, notify=removalChanged)
    def trashedCount(self) -> int:  # noqa: N802
        return sum(1 for t in self._trashed if not t.is_dir)

    @Property(float, notify=removalChanged)
    def trashedBytes(self) -> float:  # noqa: N802
        return float(sum(t.size for t in self._trashed))

    @Property(bool, notify=removalChanged)
    def purging(self) -> bool:
        return self._purging

    @Slot()
    def freeUpSpace(self) -> None:  # noqa: N802
        if not self.canFreeUpSpace or self._purging:
            return
        self._purging = True
        worker = PurgeWorker(list(self._trashed))
        worker.finished.connect(self._on_purged)
        self._purger = worker
        self.removalChanged.emit()
        worker.start()

    @Slot(object)
    def _on_purged(self, report: PurgeReport) -> None:
        self._purging = False
        self._purger = None
        self._purge = report
        gone = set(report.removed) | set(report.removed_folders)
        no_longer_trashed = gone.union(report.missing)
        self._trashed = [t for t in self._trashed if t.original not in no_longer_trashed]
        purged = []
        for entry in self._log:
            if entry.path in gone:
                entry.action = "permanent"
                purged.append(entry)
        self._write_history(purged)
        self.removalChanged.emit()

    # ---------------------------------------------------------------- undo
    @Property(bool, notify=removalChanged)
    def canUndo(self) -> bool:  # noqa: N802
        """The copies just moved to the Trash can still be put back."""
        return (
            bool(self._trashed)
            and self._purge is None
            and self._restore is None
            and not (self._restoring or self._purging or self._removing)
        )

    @Property(bool, notify=removalChanged)
    def restoring(self) -> bool:
        return self._restoring

    def _trash_reason(self, why: str) -> str:
        """Translate the known reasons for a skipped Trash operation."""
        known = {
            TRASH_ACCESS_DENIED: self.tr("the system denied access"),
            "A file with this name is already there.": self.tr(
                "a file with this name is already there"
            ),
            "Something else now has this name.": self.tr("a file with this name is already there"),
            "This file is no longer in the Trash.": self.tr("no longer in the %1").replace(
                "%1", self.trashName
            ),
            "This file is not in the Trash.": self.tr("no longer in the %1").replace(
                "%1", self.trashName
            ),
            "This folder is not in the Trash.": self.tr("no longer in the %1").replace(
                "%1", self.trashName
            ),
            "This folder is no longer in the Trash.": self.tr("no longer in the %1").replace(
                "%1", self.trashName
            ),
            "This file changed after it was moved to the Trash.": self.tr(
                "changed in the meantime"
            ),
            "This file could not be matched to the one Dupster moved.": self.tr(
                "changed in the meantime"
            ),
            "This is not a regular file any more.": self.tr("changed in the meantime"),
            "This is not a folder any more.": self.tr("changed in the meantime"),
        }
        return known.get(why, why)

    @Slot()
    def undoRemoval(self) -> None:  # noqa: N802
        if not self.canUndo:
            return
        self._restoring = True
        worker = RestoreWorker(list(self._trashed))
        worker.finished.connect(self._on_restored)
        self._restorer = worker
        self.removalChanged.emit()
        worker.start()

    @Slot(object)
    def _on_restored(self, report: RestoreReport) -> None:
        self._restoring = False
        self._restorer = None
        self._restore = report
        back = set(report.restored) | set(report.restored_folders)
        self._trashed = [t for t in self._trashed if t.original not in back]
        restored = []
        for entry in self._log:
            if entry.path in back:
                entry.action = "restored"
                restored.append(entry)
        self._write_history(restored)
        # The files are back, so the results on screen are out of date.
        self._scanned_setup = None
        self.removalChanged.emit()
        self.resultsChanged.emit()
        if report.failed:
            self.toast.emit(
                self.tr("%Ln file(s) could not be put back.", "", len(report.failed)), "error"
            )

    # ---------------------------------------------------------- removal log
    def _write_history(self, entries: list) -> None:
        try:
            self._recent_store.log_removals(
                [
                    (
                        e.time,
                        e.action if e.kind == "file" else f"folder-{e.action}",
                        e.path,
                        e.size,
                        e.kept,
                        e.sha256,
                    )
                    for e in entries
                ]
            )
        except Exception:  # noqa: BLE001 - the history is a nicety, never a blocker
            pass

    @Property("QVariantList", notify=removalChanged)
    def removalLog(self) -> list:  # noqa: N802
        return [
            {
                "name": os.path.basename(e.path.rstrip(os.sep)) or e.path,
                "folder": self.prettyPath(os.path.dirname(e.path)),
                "path": e.path,
                "kept": self.prettyPath(e.kept),
                "sha256": e.sha256,
                "size": self.formatSize(e.size) if e.kind == "file" else "",
                "time": self._format_date(e.time),
                "action": e.action,
                "kind": e.kind,
            }
            for e in self._log[:1000]
        ]

    def _log_labels(self) -> dict:
        files = [e for e in self._log if e.kind == "file"]
        return {
            "title": self.tr("Dupster removal report"),
            "created": self.tr("Created"),
            "summary": self.tr("%Ln file(s), %1", "", len(files)).replace(
                "%1", self.formatSize(sum(e.size for e in files))
            ),
            "path": self.tr("File"),
            "size": self.tr("Size"),
            "kept": self.tr("Kept copy"),
            "sha256": self.tr("SHA-256"),
            "time": self.tr("Time"),
            "action": self.tr("What happened"),
            "trash": self.tr("Moved to the %1").replace("%1", self.trashName),
            "permanent": self.tr("Deleted for good"),
            "restored": self.tr("Put back"),
            "folder": self.tr("Empty folder"),
        }

    def render_removal_log(self, fmt: str) -> str:
        labels = self._log_labels()
        if fmt == "json":
            return removal_log.to_json(self._log, app_version=__version__)
        if fmt == "html":
            return removal_log.to_html(
                self._log, labels, self.formatSize, lang=self.languageCode, app_version=__version__
            )
        return removal_log.to_text(self._log, labels, self.formatSize)

    @Slot(str, str, result=bool)
    def exportRemovalLog(self, url: str, fmt: str) -> bool:  # noqa: N802
        """Save the removal summary as json, html or txt (picked by `fmt` or the file name)."""
        path = _local_path(url)
        if not path:
            return False
        ext = os.path.splitext(path)[1].lower().lstrip(".")
        fmt = fmt or {"json": "json", "html": "html", "htm": "html"}.get(ext, "txt")
        if not ext:
            path += {"json": ".json", "html": ".html"}.get(fmt, ".txt")
        try:
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(self.render_removal_log(fmt))
        except OSError as exc:
            self.toast.emit(
                self.tr("Could not save the summary: %1").replace("%1", str(exc)), "error"
            )
            return False
        self.toast.emit(
            self.tr("Summary saved to %1").replace("%1", self.prettyPath(path)), "success"
        )
        return True

    @Slot()
    def backToResults(self) -> None:  # noqa: N802
        self._set_page("results")

    @Slot()
    def newScan(self) -> None:  # noqa: N802
        self._cancel_worker()
        self._set_page("start")
        self.setupChanged.emit()

    # --------------------------------------------------------------- helpers
    @Slot(float, result=str)
    def formatSize(self, n: float) -> str:  # noqa: N802
        return self._lang.size(n)

    @Slot(int, result=str)
    def formatCount(self, n: int) -> str:  # noqa: N802
        return self._lang.count(n)

    @Slot(str, result=str)
    def prettyPath(self, path: str) -> str:  # noqa: N802
        if not path:
            return ""
        home = os.path.expanduser("~")
        if path == home:
            return "~"
        if path.startswith(home + os.sep):
            return "~" + path[len(home) :]
        return path
