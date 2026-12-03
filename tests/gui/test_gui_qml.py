from PySide6.QtCore import QObject

from .helpers import pump


def test_every_screen_loads_without_qml_warnings(qtbot, make_ui, library):
    root, _ = library
    controller, window, warnings = make_ui(root)
    controller.startScan()
    qtbot.waitUntil(lambda: controller.page == "results", timeout=20_000)
    for mode in ("list", "grid", "compare"):
        controller.setViewMode(mode)
        pump(150)
    controller.setThemeMode("dark")
    pump(100)
    assert window.findChild(QObject, "confirmDialog") is not None
    assert window.findChild(QObject, "aboutDialog") is not None
    controller.removeMarked(True)
    qtbot.waitUntil(lambda: controller.page == "done", timeout=20_000)
    pump(200)
    controller.newScan()
    pump(200)
    assert window.grabWindow().width() > 0
    assert warnings == []


def test_icon_provider_tints_icons(qapp):
    from PySide6.QtCore import QSize

    from dupster.ui.gui.icons import render_icon

    image = render_icon("trash-2", "ffdc2626", QSize(48, 48))
    assert image.width() == 48
    colors = {
        image.pixelColor(x, y).name()
        for x in range(48)
        for y in range(48)
        if image.pixelColor(x, y).alpha() > 200
    }
    assert "#dc2626" in colors
    missing = render_icon("does-not-exist", "000000", QSize(16, 16))
    assert missing.width() == 16


def test_self_test_opens_the_window_and_exits_cleanly(qapp, capsys):
    from dupster.ui.gui.app import run_app

    assert run_app(self_test=True) == 0
    assert "self-test passed" in capsys.readouterr().out
