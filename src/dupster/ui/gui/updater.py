"""Background update check for the desktop app.

The check runs on a worker thread and startup failures stay silent.
Manual check failures show the reason in Settings. Standalone builds and
Windows installer builds can update after verifying SHA256SUMS.txt.
"""


import os
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Callable, Optional

from PySide6.QtCore import (
    Property,
    QCoreApplication,
    QObject,
    QProcess,
    QProcessEnvironment,
    QSettings,
    QStandardPaths,
    QTimer,
    Signal,
    Slot,
)
from PySide6.QtGui import QTextDocument

from dupster import __version__
from dupster.application import updates as up

SETTING = "updates/check"
STARTUP_DELAY_MS = 2500


class _CheckWorker(QObject):
    found = Signal(int, object)
    done = Signal(int, str)

    def __init__(self, generation: int, current: str, fetch: up.Fetch):
        super().__init__()
        self._generation, self._current, self._fetch = generation, current, fetch

    def start(self) -> None:
        threading.Thread(target=self._run, name="dupster-update-check", daemon=True).start()

    def _run(self) -> None:
        try:
            release = up.check_for_update(self._current, fetch=self._fetch)
        except Exception as exc:  # noqa: BLE001 - report failed network and release parsing
            detail = " ".join(str(exc).split())[:300] or type(exc).__name__
            self.done.emit(self._generation, detail)
            return
        if release is not None:
            self.found.emit(self._generation, release)
        else:
            self.done.emit(self._generation, "")


class _InstallWorker(QObject):
    installed = Signal(str)
    failed = Signal(str)

    def __init__(
        self,
        release: up.Release,
        asset: str,
        target: str,
        system: str,
        fetch: up.Fetch,
        *,
        installer: bool = False,
    ):
        super().__init__()
        self._release, self._asset, self._target = release, asset, target
        self._system, self._fetch = system, fetch
        self._installer = installer

    def start(self) -> None:
        threading.Thread(target=self._run, name="dupster-update-install", daemon=True).start()

    def _run(self) -> None:
        try:
            data = up.download_verified(self._release, self._asset, fetch=self._fetch)
            if self._installer:
                target = Path(self._target)
                target.parent.mkdir(parents=True, exist_ok=True)
                fd, staged = tempfile.mkstemp(dir=target.parent)
                try:
                    with os.fdopen(fd, "wb") as handle:
                        handle.write(data)
                    os.replace(staged, target)
                finally:
                    Path(staged).unlink(missing_ok=True)
                self.installed.emit(str(target))
            else:
                self.installed.emit(up.install_binary(data, self._target, system=self._system))
        except Exception as exc:  # noqa: BLE001
            self.failed.emit(str(exc))


def _launch_and_quit(path: str, arguments: list[str]) -> None:
    process = QProcess()
    environment = QProcessEnvironment.systemEnvironment()
    # A one-file build must unpack its own bundle after the old process exits.
    environment.insert("PYINSTALLER_RESET_ENVIRONMENT", "1")
    process.setProcessEnvironment(environment)
    process.setProgram(path)
    process.setArguments(arguments)
    started = process.startDetached()
    if isinstance(started, tuple):
        started = started[0]
    if not started:
        raise up.UpdateError(process.errorString())

    QCoreApplication.quit()


def restart_into(path: str) -> None:
    _launch_and_quit(path, ["gui"])


def launch_installer(path: str) -> None:
    scope = up.windows_install_scope(sys.executable)
    if scope is None:
        raise up.UpdateError("Could not find the registered Dupster installation")
    arguments = [f"/UPDATE={os.getpid()}"]
    if scope:
        arguments.append("/ALLUSERS")
    _launch_and_quit(path, arguments)


def _installer_cache() -> Path:
    cache = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.CacheLocation)
    return Path(cache) / "updates"


class Updater(QObject):
    changed = Signal()
    message = Signal(str, str)
    errorDetails = Signal(str, str)

    def __init__(
        self,
        settings: QSettings,
        open_url: Callable[[str], None],
        current: str = __version__,
        parent: Optional[QObject] = None,
    ):
        super().__init__(parent)
        self._settings = settings
        self._open_url = open_url
        self._current = current
        self._state = "idle"
        self._check_error = ""
        self._release: Optional[up.Release] = None
        self._dismissed = False
        self._generation = 0
        self._worker: Optional[QObject] = None
        # Hooks the tests replace.
        self.fetch: up.Fetch = up.http_fetch
        self.kind: up.InstallKind = up.install_kind()
        self.platform: str = sys.platform
        self.restart: Callable[[str], None] = restart_into
        self.run_installer: Callable[[str], None] = launch_installer
        self.target: Optional[str] = None  # the file to replace; defaults to this executable
        if self.kind is up.InstallKind.GUI_INSTALLER:
            cutoff = time.time() - 24 * 60 * 60
            for setup in _installer_cache().glob("dupster-setup-*.exe"):
                try:
                    if setup.stat().st_mtime < cutoff:
                        setup.unlink()
                except OSError:
                    pass
        elif self.kind is not up.InstallKind.OTHER:
            up.cleanup_previous_update(up.update_target(self.kind))

    # ------------------------------------------------------------ properties
    @Property(bool, notify=changed)
    def enabled(self) -> bool:
        value = self._settings.value(SETTING, True)
        return value not in (False, "false", "0", 0)

    @Slot(bool)
    def setEnabled(self, value: bool) -> None:  # noqa: N802
        self._settings.setValue(SETTING, bool(value))
        if not value:
            self._generation += 1
            if self._state == "checking":
                self._state = "idle"
        self.changed.emit()

    @Property(str, notify=changed)
    def state(self) -> str:
        return self._state

    @Property(str, notify=changed)
    def checkError(self) -> str:  # noqa: N802
        return self._check_error

    @Property(str, notify=changed)
    def currentVersion(self) -> str:  # noqa: N802
        return self._current

    @Property(str, notify=changed)
    def latestVersion(self) -> str:  # noqa: N802
        return str(self._release.version) if self._release else ""

    @Property(str, notify=changed)
    def releaseUrl(self) -> str:  # noqa: N802
        return self._release.url if self._release else up.RELEASES_URL

    @Property(str, notify=changed)
    def releaseNotes(self) -> str:  # noqa: N802
        if self._release is None:
            return ""
        markdown = self._release.notes.partition("<!-- dupster-downloads -->")[0].strip()
        document = QTextDocument()
        document.setMarkdown(markdown[:16000])
        return document.toPlainText().strip()

    @Property(bool, notify=changed)
    def bannerVisible(self) -> bool:  # noqa: N802
        return self._state in ("available", "installing", "installed") and not self._dismissed

    @Property(bool, notify=changed)
    def canSelfUpdate(self) -> bool:  # noqa: N802
        return self._asset() is not None

    def _asset(self) -> Optional[str]:
        if not up.can_self_update(self.kind, self.platform):
            return None
        name = up.update_asset(self.kind, self.platform)
        if name is None:
            return None
        if self._release is not None and name not in self._release.assets:
            return None
        return name

    # ----------------------------------------------------------------- slots
    def schedule_startup_check(self) -> None:
        if self.enabled:
            QTimer.singleShot(STARTUP_DELAY_MS, self, lambda: self.check(False))

    @Slot(bool)
    def check(self, manual: bool = True) -> None:
        if self._state in ("checking", "installing") or (not manual and not self.enabled):
            return
        self._generation += 1
        self._state = "checking"
        self._check_error = ""
        self._manual = manual
        worker = _CheckWorker(self._generation, self._current, self.fetch)
        worker.found.connect(self._on_found)
        worker.done.connect(self._on_done)
        self._worker = worker
        self.changed.emit()
        worker.start()

    @Slot(int, object)
    def _on_found(self, generation: int, release: up.Release) -> None:
        if generation != self._generation:
            return
        self._release = release
        self._state = "available"
        self._dismissed = False
        self.changed.emit()

    @Slot(int, str)
    def _on_done(self, generation: int, error: str) -> None:
        if generation != self._generation:
            return
        if error:
            self._state = "check_failed" if self._manual else "idle"
            self._check_error = error if self._manual else ""
            self.changed.emit()
            return
        self._state = "current"
        self.changed.emit()
        if getattr(self, "_manual", False):
            self.message.emit(self.tr("You have the latest version."), "success")

    @Slot()
    def dismiss(self) -> None:
        self._dismissed = True
        self.changed.emit()

    @Slot()
    def openReleasePage(self) -> None:  # noqa: N802
        self._open_url(self.releaseUrl)

    @Slot()
    def install(self) -> None:
        """Update in place when this is a standalone build, otherwise open the release page."""
        asset = self._asset()
        if self._release is None or asset is None:
            self.openReleasePage()
            return
        if self._state == "installing":
            return
        self._state = "installing"
        installer = self.kind is up.InstallKind.GUI_INSTALLER
        target = self.target or (
            str(_installer_cache() / f"dupster-setup-{os.getpid()}.exe")
            if installer
            else up.update_target(self.kind)
        )
        worker = _InstallWorker(
            self._release, asset, target, self.platform, self.fetch, installer=installer
        )
        worker.installed.connect(self._on_installed)
        worker.failed.connect(self._on_install_failed)
        self._worker = worker
        self.changed.emit()
        worker.start()

    @Slot(str)
    def _on_installed(self, path: str) -> None:
        try:
            if self.kind is up.InstallKind.GUI_INSTALLER:
                self.run_installer(path)
            else:
                self.restart(path)
        except up.UpdateError as exc:
            self._on_install_failed(str(exc))
            return
        self._state = "installed"
        self.changed.emit()

    @Slot(str)
    def _on_install_failed(self, reason: str) -> None:
        self._state = "available"
        self.changed.emit()
        self.errorDetails.emit(
            self.tr("The update could not be installed. Opening the download page instead."),
            reason,
        )
        self.openReleasePage()
