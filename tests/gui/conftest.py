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
    return QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)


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
