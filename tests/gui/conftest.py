import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QSettings  # noqa: E402


@pytest.fixture(scope="session")
def qapp():
    from dupster.ui.gui.app import create_app

    return create_app(["dupster-test"])


@pytest.fixture()
def settings(tmp_path):
    store = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    store.setValue("language", "en")  # tests read English text, whatever the runner's locale
    store.setValue("window/maximized", False)  # a known 1440x900 window
    return store


def _write(p: Path, data: bytes, mtime: float) -> str:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    os.utime(p, (mtime, mtime))
    return str(p)


def _jpeg_bytes() -> bytes:
    from PySide6.QtCore import QBuffer, QByteArray, QIODevice
    from PySide6.QtGui import QColor, QImage

    image = QImage(64, 48, QImage.Format.Format_RGB32)
    image.fill(QColor("#38bdf8"))
    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "JPG")
    buffer.close()
    return bytes(data.data())


@pytest.fixture()
def library(tmp_path, qapp):
    root = tmp_path / "library"
    photo = _jpeg_bytes()
    doc = b"%PDF-" + b"d" * 9_000
    files = {
        "original": _write(root / "Pictures" / "IMG_1.jpg", photo, 1_000_000),
        "backup": _write(root / "Backup" / "IMG_1.jpg", photo, 2_000_000),
        "copy": _write(root / "Desktop" / "deep" / "IMG_1 (1).jpg", photo, 3_000_000),
        "doc": _write(root / "Docs" / "tax.pdf", doc, 1_000_000),
        "doc_copy": _write(root / "Downloads" / "tax (1).pdf", doc, 1_500_000),
        "hidden": _write(root / ".cache" / "blob.bin", b"h" * 5000, 1_000_000),
        "hidden_copy": _write(root / ".cache" / "blob2.bin", b"h" * 5000, 1_000_000),
        "unique": _write(root / "Docs" / "notes.txt", b"unique", 1_000_000),
    }
    return root, files


class FakeDesktop:
    """Records every URL, Trash and file-manager call instead of touching the OS.

    The fake Trash is a freedesktop-style folder in the test's tmp dir, so
    "Free up space now" can find and delete what was trashed.
    """

    def __init__(self, root: Path):
        self.urls: list = []
        self.trashed: list = []
        self.locations: list = []
        self.trash_opened = 0
        self.report_location = True
        self.trash_dir = root / "Trash" / "files"
        self.trash_dir.mkdir(parents=True)

    def open_url(self, url: str) -> None:
        self.urls.append(url)

    def trash(self, path: str):
        import shutil

        self.trashed.append(path)
        target = self.trash_dir / f"{len(self.trashed)}-{os.path.basename(path)}"
        shutil.move(path, target)  # the file leaves its folder, like a real Trash
        self.locations.append(str(target))
        return str(target) if self.report_location else None

    def open_trash(self) -> bool:
        self.trash_opened += 1
        return True


@pytest.fixture()
def desktop(tmp_path):
    return FakeDesktop(tmp_path / "fake-trash")


@pytest.fixture()
def make_ui(qapp, settings, desktop):
    """Build the real window around a controller whose OS hooks are fakes."""
    from PySide6.QtCore import QCoreApplication, QEvent

    from dupster.application.updates import InstallKind
    from dupster.ui.gui.app import create_engine
    from dupster.ui.gui.controller import Controller

    from .helpers import pump

    made = []

    def build(folder=None, fetch=None):
        controller = Controller(folder=str(folder) if folder else None, settings=settings)
        controller.trash_fn = desktop.trash
        controller.open_url = desktop.open_url
        controller.open_trash_fn = desktop.open_trash
        updater = controller.updater
        updater.kind = InstallKind.OTHER
        updater.fetch = fetch or (lambda url: (_ for _ in ()).throw(OSError("offline")))
        updater.restart = lambda path: None
        engine = create_engine(controller)
        warnings: list = []
        engine.warnings.connect(lambda ws: warnings.extend(w.toString() for w in ws))
        assert engine.rootObjects(), "Main.qml failed to load"
        window = engine.rootObjects()[0]
        pump(150)
        made.append((controller, engine))
        return controller, window, warnings

    yield build

    for controller, engine in made:
        controller.shutdown()
        for root in engine.rootObjects():
            root.close()
        # Tear the QML scene down while the backend it binds to still exists.
        engine.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        pump(50)
