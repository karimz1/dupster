"""Start the Dupster desktop app."""

import os
import sys
import time
import traceback
from pathlib import Path
from typing import Optional

from PySide6.QtCore import QCoreApplication, QObject, QSettings, Qt, QTimer, QUrl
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
CJK_FAMILY = "Dupster Sans SC"
# Used for characters Inter does not have, in this order. The bundled Chinese
# font comes first so the app looks the same everywhere; the system fonts after
# it cover rarer characters in file names.
FALLBACK_FAMILIES = [
    CJK_FAMILY,
    "PingFang SC",
    "Microsoft YaHei UI",
    "Microsoft YaHei",
    "Noto Sans CJK SC",
    "Source Han Sans SC",
    "WenQuanYi Micro Hei",
]


def load_fonts() -> str:
    """Register the bundled fonts so every OS renders the same typography."""
    family = None
    fonts = ASSETS / "fonts"
    for font in sorted([*fonts.glob("*.ttf"), *fonts.glob("*.otf")]):
        font_id = QFontDatabase.addApplicationFont(str(font))
        families = QFontDatabase.applicationFontFamilies(font_id) if font_id >= 0 else []
        if families and families[0] == FONT_FAMILY:
            family = FONT_FAMILY
    family = family or FONT_FAMILY
    QFont.insertSubstitutions(family, FALLBACK_FAMILIES)
    return family


def _throwaway_settings() -> QSettings:
    """Keep the self-test from touching the user's settings and recent folders."""
    import tempfile

    folder = tempfile.mkdtemp(prefix="dupster-self-test-")
    settings = QSettings(str(Path(folder) / "settings.ini"), QSettings.Format.IniFormat)
    # A fixed 1440x900 window, so self-test screenshots look the same everywhere.
    settings.setValue("window/maximized", False)
    return settings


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
    font.setFamilies([font.family(), *FALLBACK_FAMILIES])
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
    controller.engine = engine
    engine.load(QUrl.fromLocalFile(str(QML_DIR / "Main.qml")))
    return engine


def self_test_report(engine: QQmlApplicationEngine) -> list:
    """What `dupster gui --self-test` checks once the window is up."""
    problems = []
    roots = engine.rootObjects()
    if not roots:
        return ["the main window did not load"]
    window = roots[0]
    if not window.isVisible():
        problems.append("the main window is not visible")
    if window.findChild(QObject, "startTitle") is None:
        problems.append("the start page is missing")
    if QFontDatabase.families().count(FONT_FAMILY) == 0:
        problems.append("the Inter font is missing")
    if CJK_FAMILY not in QFontDatabase.families():
        problems.append("the Chinese font is missing")
    from PIL import features

    for codec in ("jpg", "webp"):
        if not features.check(codec):
            problems.append(f"Pillow cannot read {codec}")
    try:
        import pillow_heif  # noqa: F401
    except ImportError:
        print("self-test: note: HEIC previews are not available", file=sys.stderr)
    return problems


def _teardown(engine: QQmlApplicationEngine, controller: Controller) -> None:
    """Destroy the window before the backend it binds to, so QML sees no nulls."""
    from PySide6.QtCore import QEvent

    controller.shutdown()
    for root in engine.rootObjects():
        root.setProperty("visible", False)
    engine.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


def run_app(
    folder: Optional[str] = None, argv: Optional[list] = None, self_test: bool = False
) -> int:
    app = create_app(argv)
    settings = QSettings() if not self_test else _throwaway_settings()
    controller = Controller(folder=folder, settings=settings)
    engine = create_engine(controller)
    if not engine.rootObjects():
        print("Dupster could not load its window.", file=sys.stderr)
        return 1
    app.aboutToQuit.connect(controller.shutdown)
    if self_test:
        result = {"code": 1}
        shot = os.environ.get("DUPSTER_SELF_TEST_SCREENSHOT", "")
        expect = os.environ.get("DUPSTER_SELF_TEST_EXPECT_GROUPS", "")
        window = engine.rootObjects()[0]

        def save(suffix: str) -> None:
            if shot:
                root, ext = os.path.splitext(shot)
                path = f"{root}-{suffix}{ext or '.png'}"
                ok = window.grabWindow().save(path)
                print(f"self-test: screenshot {path}" + ("" if ok else " FAILED"))

        def finish(problems: list) -> None:
            for problem in problems:
                print(f"self-test: {problem}", file=sys.stderr)
            if not problems:
                print(f"Dupster {__version__} self-test passed ({QGuiApplication.platformName()})")
            result["code"] = 1 if problems else 0
            # Exit the event loop directly instead of app.quit(): quit() closes
            # the window while quitOnLastWindowClosed is active, queueing a second
            # Quit event that outlives app.exec() and breaks later QEventLoops.
            app.exit(result["code"])

        def scanned(started: float) -> None:
            if controller.page != "results":
                if time.monotonic() - started > 120:
                    finish(["the scan did not finish within 2 minutes"])
                else:
                    QTimer.singleShot(200, lambda: scanned(started))
                return
            QTimer.singleShot(800, lambda: report_scan())

        def report_scan() -> None:
            save("results")
            groups, files = controller.groupCount, controller.filesScanned
            print(f"self-test: scanned {files} files, found {groups} groups of duplicates")
            problems = []
            if expect and groups != int(expect):
                problems.append(f"expected {expect} duplicate groups, found {groups}")
            finish(problems)

        def check(engine=engine) -> None:
            problems = self_test_report(engine)
            save("start")
            if problems or not folder:
                finish(problems)
                return
            controller.setMinSizeIndex(0)
            controller.startScan()
            scanned(time.monotonic())

        QTimer.singleShot(1500, check)
        app.exec()
        _teardown(engine, controller)
        return result["code"]
    controller.updater.schedule_startup_check()
    previous_hook = sys.excepthook

    def report_exception(exc_type, exc_value, exc_traceback) -> None:
        previous_hook(exc_type, exc_value, exc_traceback)
        if issubclass(exc_type, Exception):
            details = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
            controller.errorDetails.emit("", details)

    sys.excepthook = report_exception
    try:
        return app.exec()
    finally:
        sys.excepthook = previous_hook
        _teardown(engine, controller)


if __name__ == "__main__":  # pragma: no cover
    sys.exit(run_app(sys.argv[1] if len(sys.argv) > 1 else None))
