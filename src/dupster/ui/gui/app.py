"""Start the Dupster desktop app."""

import sys
from pathlib import Path
from typing import Optional

from PySide6.QtCore import QCoreApplication, Qt, QUrl
from PySide6.QtGui import QFont, QFontDatabase, QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

from dupster import __version__
from dupster.ui.gui.controller import Controller
from dupster.ui.gui.icons import IconProvider
from dupster.ui.gui.previews import ThumbnailProvider

HERE = Path(__file__).resolve().parent
QML_DIR = HERE / "qml"
ASSETS = HERE / "assets"
FONT_FAMILY = "Inter"


def load_fonts() -> str:
    """Register the bundled Inter font so every OS renders the same typography."""
    family = None
    for font in sorted((ASSETS / "fonts").glob("*.ttf")):
        font_id = QFontDatabase.addApplicationFont(str(font))
        families = QFontDatabase.applicationFontFamilies(font_id) if font_id >= 0 else []
        family = family or (families[0] if families else None)
    return family or FONT_FAMILY


def create_app(argv: Optional[list] = None) -> QGuiApplication:
    app = QGuiApplication.instance()
    if app is not None:
        return app  # type: ignore[return-value]
    # Dupster draws every control itself: never pick up a native style, so the
    # app looks identical on Windows, macOS and Linux.
    QQuickStyle.setStyle("Basic")
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QGuiApplication(argv if argv is not None else sys.argv[:1])
    QCoreApplication.setOrganizationName("karimz1")
    QCoreApplication.setOrganizationDomain("github.com/karimz1")
    QCoreApplication.setApplicationName("Dupster")
    QCoreApplication.setApplicationVersion(__version__)
    app.setWindowIcon(QIcon(str(ASSETS / "dupster-mark.svg")))
    font = QFont(load_fonts())
    font.setPixelSize(14)
    font.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    app.setFont(font)
    return app


def create_engine(controller: Controller) -> QQmlApplicationEngine:
    engine = QQmlApplicationEngine()
    engine.addImageProvider("icons", IconProvider())
    engine.addImageProvider("thumbs", ThumbnailProvider())
    engine.addImportPath(str(QML_DIR))
    engine.rootContext().setContextProperty("backend", controller)
    engine.rootContext().setContextProperty("appVersion", __version__)
    engine.rootContext().setContextProperty(
        "logoUrl", QUrl.fromLocalFile(str(ASSETS / "dupster-mark.svg"))
    )
    engine.load(QUrl.fromLocalFile(str(QML_DIR / "Main.qml")))
    return engine


def run_app(folder: Optional[str] = None, argv: Optional[list] = None) -> int:
    app = create_app(argv)
    controller = Controller(folder=folder)
    engine = create_engine(controller)
    if not engine.rootObjects():
        print("Dupster could not load its window.", file=sys.stderr)
        return 1
    app.aboutToQuit.connect(controller.shutdown)
    controller.updater.schedule_startup_check()
    code = app.exec()
    controller.shutdown()
    del engine
    return code


if __name__ == "__main__":  # pragma: no cover
    sys.exit(run_app(sys.argv[1] if len(sys.argv) > 1 else None))
