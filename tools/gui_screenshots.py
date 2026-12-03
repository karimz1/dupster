#!/usr/bin/env python3
"""Render screenshots of every desktop app screen.

Uses a throwaway HOME so the demo data, settings and Trash stay out of the way:

    python tools/generate_gui_demo.py temp/demo-home
    xvfb-run -a python tools/gui_screenshots.py temp/demo-home temp/screenshots

Any Qt platform works; under ``offscreen`` Qt Quick falls back to software
rendering, which cannot draw shadows, so a virtual X display gives truer shots.
"""

import argparse
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("demo", type=Path, help="Demo home made by generate_gui_demo.py")
    parser.add_argument("out", type=Path)
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--height", type=int, default=900)
    args = parser.parse_args()

    work = Path(tempfile.mkdtemp(prefix="dupster-shots-"))
    home = work / "home"
    shutil.copytree(args.demo, home, symlinks=True)
    os.environ["HOME"] = str(home)
    os.environ["XDG_CONFIG_HOME"] = str(work / "config")
    os.environ["XDG_DATA_HOME"] = str(home / ".local" / "share")
    os.environ["XDG_CACHE_HOME"] = str(work / "cache")
    os.environ["MESA_SHADER_CACHE_DIR"] = str(work / "cache" / "mesa")
    args.out.mkdir(parents=True, exist_ok=True)

    from PySide6.QtCore import QCoreApplication, QEventLoop, QObject, QSettings
    from PySide6.QtQuick import QQuickWindow  # noqa: F401  (registers the window type)

    from dupster.ui.gui.app import create_app, create_engine
    from dupster.ui.gui.controller import Controller

    app = create_app([sys.argv[0]])
    settings = QSettings()
    settings.setValue(
        "recentFolders", [str(home / "Pictures"), str(home / "Downloads"), str(home / "Documents")]
    )
    settings.setValue("theme", "light")
    controller = Controller(settings=settings)
    engine = create_engine(controller)
    window = engine.rootObjects()[0]
    window.setProperty("width", args.width)
    window.setProperty("height", args.height)

    def pump(ms: int) -> None:
        end = time.monotonic() + ms / 1000
        while time.monotonic() < end:
            QCoreApplication.processEvents(QEventLoop.ProcessEventsFlag.AllEvents, 20)
            time.sleep(0.005)

    def wait_for(cond, timeout=60.0) -> None:
        end = time.monotonic() + timeout
        while not cond():
            if time.monotonic() > end:
                raise TimeoutError("UI did not reach the expected state")
            pump(50)

    def shot(name: str, settle: int = 900) -> None:
        pump(settle)
        path = args.out / f"{name}.png"
        window.grabWindow().save(str(path))
        print(path)

    shot("01-start-empty", 1200)

    controller.chooseFolder(str(home))
    controller.setMinSizeIndex(0)
    shot("02-start-ready")

    # A frozen, mid-scan state: the real demo scan finishes too fast to catch.
    controller._set_page("scan")
    controller._stage, controller._files_found, controller._done, controller._total = (
        "compare",
        18_436,
        11_208,
        18_436,
    )
    controller._current_dir = str(home / "Pictures" / "Iceland Trip")
    controller._elapsed = 14.0
    controller.scanChanged.emit()
    shot("03-scanning", 1200)

    controller._set_page("start")
    pump(300)
    controller.startScan()
    wait_for(lambda: controller.page == "results")
    controller._clock.stop()

    def first_image_group():
        for g in controller.groups.visible:
            if g.kind.value == "image" and len(g.files) >= 3:
                return g
        return controller.groups.visible[0]

    g = first_image_group()
    controller.selectFile(g.files[0].path)
    shot("04-results-list", 1500)

    controller.setViewMode("grid")
    controller.setFilterKind("image")
    controller.selectFile(g.files[0].path)
    shot("05-results-grid-photos", 1500)
    controller.setFilterKind("all")

    controller.setViewMode("compare")
    controller.selectFile(g.files[0].path)
    shot("06-results-compare", 1500)

    controller.setViewMode("list")
    dialog = window.findChild(QObject, "confirmDialog")
    from PySide6.QtCore import QMetaObject

    QMetaObject.invokeMethod(dialog, "open")
    shot("07-confirm-trash", 900)
    QMetaObject.invokeMethod(dialog, "close")
    pump(300)

    controller.setThemeMode("dark")
    shot("08-dark-results-list", 1200)
    controller.setViewMode("grid")
    shot("09-dark-results-grid", 1200)
    controller.setViewMode("compare")
    controller.selectFile(g.files[0].path)
    shot("10-dark-compare", 1200)
    controller.setViewMode("list")

    controller.setThemeMode("light")
    controller.removeMarked(False)
    wait_for(lambda: controller.page == "done")
    shot("11-done", 1200)

    trash = home / ".local" / "share" / "Trash" / "files"
    print(f"trash now holds {len(list(trash.iterdir())) if trash.is_dir() else 0} files")
    controller.shutdown()
    del engine
    app.quit()
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
