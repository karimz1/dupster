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
    controller.removeMarked()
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
    from PySide6.QtCore import QCoreApplication, QEventLoop, QTimer

    from dupster.ui.gui.app import run_app

    assert run_app(self_test=True) == 0
    assert "self-test passed" in capsys.readouterr().out
    # Self-test teardown must not leave a stray Quit event that aborts later QEventLoops.
    QCoreApplication.processEvents()
    loop = QEventLoop()
    QTimer.singleShot(20, lambda: loop.exit(42))
    assert loop.exec() == 42


def test_self_test_scans_a_folder_and_checks_the_groups(qapp, capsys, tmp_path, monkeypatch):
    from dupster.ui.gui.app import run_app

    data = tmp_path / "Fotos äöü"
    data.mkdir()
    for name in ("a.bin", "b.bin"):
        (data / name).write_bytes(b"same content" * 100)
    (data / "c.bin").write_bytes(b"different" * 100)
    shot = tmp_path / "shot"
    monkeypatch.setenv("DUPSTER_SELF_TEST_EXPECT_GROUPS", "1")
    monkeypatch.setenv("DUPSTER_SELF_TEST_SCREENSHOT", str(shot))
    assert run_app(str(data), self_test=True) == 0
    out = capsys.readouterr().out
    assert "found 1 groups of duplicates" in out
    assert (tmp_path / "shot-results.png").exists()

    monkeypatch.setenv("DUPSTER_SELF_TEST_EXPECT_GROUPS", "2")
    monkeypatch.delenv("DUPSTER_SELF_TEST_SCREENSHOT")
    assert run_app(str(data), self_test=True) != 0
