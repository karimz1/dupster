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


def demo_release_feed():
    """Pretend GitHub has a newer release, so the update banner can be shown."""
    import json

    from dupster import __version__
    from dupster.application.updates import RELEASES_API, parse_version

    v = parse_version(__version__)
    newer = f"v{v.major}.{v.minor + 1}.0"
    payload = [
        {
            "tag_name": newer,
            "prerelease": False,
            "draft": False,
            "html_url": f"https://github.com/karimz1/dupster/releases/tag/{newer}",
            "assets": [],
        }
    ]
    return lambda url: json.dumps(payload).encode() if url == RELEASES_API else b""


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

    import dupster
    import dupster.ui.gui.controller as controller_mod
    from dupster.ui.gui.app import create_app, create_engine
    from dupster.ui.gui.controller import Controller

    # README shots should show the stable 0.2.0 version, even if this branch
    # is still on a release candidate.
    dupster.__version__ = controller_mod.__version__ = "0.2.0"

    app = create_app([sys.argv[0]])
    settings = QSettings()
    recent = ["Pictures", "Downloads", "Documents", "Desktop", "Music", "Videos"]
    recent += ["Pictures/Iceland Trip", "Documents/Taxes", "Old Backup (USB)"]
    settings.setValue("recentFolders", [str(home / name) for name in recent])
    settings.setValue("theme", "light")
    settings.setValue("window/maximized", False)
    settings.setValue("language", "en")
    controller = Controller(settings=settings)
    controller.open_url = lambda url: None
    controller.open_trash_fn = lambda: True
    trash_dir = home / ".local" / "share" / "Trash" / "files"
    trash_dir.mkdir(parents=True, exist_ok=True)
    n = [0]

    def fake_trash(path):
        n[0] += 1
        target = trash_dir / f"{n[0]}-{Path(path).name}"
        shutil.move(path, target)
        return str(target)

    controller.trash_fn = fake_trash
    controller.updater.fetch = demo_release_feed()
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
    window.setProperty("width", 860)
    window.setProperty("height", 820)
    shot("01b-start-narrow", 1200)
    window.setProperty("width", args.width)
    window.setProperty("height", args.height)
    pump(400)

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
    # The demo folder is small, so the real duration is "0.0 s"; use a
    # realistic one so the subtitle does not look unfinished.
    controller._scan_seconds = 12.4
    controller.resultsChanged.emit()

    def group_where(pred):
        return next((g for g in controller.groups.visible if pred(g)), controller.groups.visible[0])

    g = group_where(lambda g: g.kind.value == "image" and len(g.files) >= 3)
    text_group = group_where(lambda g: g.files[0].name == "Pancakes.md")
    heic_group = group_where(lambda g: g.files[0].name.endswith(".HEIC"))
    psd_group = group_where(lambda g: g.files[0].name.endswith(".psd"))
    plain_group = group_where(lambda g: g.files[0].name.endswith(".zip"))
    controller.selectFile(g.files[0].path)
    shot("04-results-list", 1500)
    controller.setLanguage("de")
    shot("04b-results-list-german", 1500)
    controller.setViewMode("grid")
    shot("04c-results-grid-german", 1500)
    controller.setViewMode("list")
    controller.setLanguage("zh_CN")
    shot("04d-results-list-chinese", 1500)
    controller.setViewMode("compare")
    controller.selectFile(g.files[0].path)
    shot("04e-compare-chinese", 1500)
    controller.setViewMode("list")
    controller.setLanguage("en")
    controller.selectFile(g.files[0].path)

    controller.setViewMode("grid")
    controller.setFilterKind("image")
    controller.selectFile(g.files[0].path)
    shot("05-results-grid-photos", 1800)
    controller.setFilterKind("all")

    controller.setViewMode("compare")
    controller.selectFile(g.files[0].path)
    shot("06-compare-photo", 1500)
    controller.selectFile(heic_group.files[0].path)
    shot("07-compare-heic", 1800)
    controller.selectFile(psd_group.files[0].path)
    shot("08-compare-psd", 1800)
    controller.selectFile(text_group.files[0].path)
    shot("09-compare-text", 1200)
    controller.selectFile(plain_group.files[0].path)
    shot("10-compare-no-preview", 1200)

    controller.setViewMode("list")
    controller.selectFile(g.files[0].path)
    dialog = window.findChild(QObject, "confirmDialog")
    from PySide6.QtCore import QMetaObject

    QMetaObject.invokeMethod(dialog, "open")
    shot("11-confirm-trash", 900)
    QMetaObject.invokeMethod(dialog, "close")
    pump(300)

    controller.setThemeMode("dark")
    shot("12-dark-results-list", 1200)
    controller.setViewMode("grid")
    shot("13-dark-results-grid", 1500)
    controller.setViewMode("compare")
    controller.selectFile(g.files[0].path)
    shot("14-dark-compare", 1200)
    controller.setViewMode("list")
    controller.setThemeMode("light")

    controller.updater.check(False)
    wait_for(lambda: controller.updater.state == "available")
    shot("15-update-banner", 900)
    settings_dialog = window.findChild(QObject, "settingsDialog")
    QMetaObject.invokeMethod(settings_dialog, "open")
    shot("16-about-version", 900)
    QMetaObject.invokeMethod(settings_dialog, "close")
    controller.updater.dismiss()
    pump(400)

    controller.setRemoveEmptyFolders(True)
    controller.removeMarked()
    wait_for(lambda: controller.page == "done")
    shot("17-done-free-up-space", 1200)
    controller.setThemeMode("dark")
    shot("18-dark-done", 1000)
    controller.setThemeMode("light")
    free_dialog = window.findChild(QObject, "freeSpaceDialog")
    QMetaObject.invokeMethod(free_dialog, "open")
    shot("19-free-up-space-confirm", 900)
    QMetaObject.invokeMethod(free_dialog, "close")
    pump(300)
    controller.freeUpSpace()
    wait_for(lambda: not controller.purging)
    shot("20-done-space-freed", 1200)
    controller.setLanguage("de")
    shot("21-done-space-freed-german", 1000)
    controller.setLanguage("en")

    trash = home / ".local" / "share" / "Trash" / "files"
    print(f"trash now holds {len(list(trash.iterdir())) if trash.is_dir() else 0} files")
    from dupster.ui.gui.app import _teardown

    _teardown(engine, controller)
    app.quit()
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
