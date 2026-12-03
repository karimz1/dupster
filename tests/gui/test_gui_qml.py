from PySide6.QtCore import QObject

from .helpers import pump, wait_for


def test_every_screen_loads_without_qml_warnings(qapp, settings, library):
    from dupster.ui.gui.app import create_engine
    from dupster.ui.gui.controller import Controller

    root, _ = library
    controller = Controller(folder=str(root), settings=settings)
    controller.trash_fn = lambda path: None
    engine = create_engine(controller)
    warnings = []
    engine.warnings.connect(lambda ws: warnings.extend(w.toString() for w in ws))
    assert engine.rootObjects(), "Main.qml failed to load"
    window = engine.rootObjects()[0]
    pump(200)

    controller.startScan()
    pump(50)
    wait_for(lambda: controller.page == "results")
    for mode in ("list", "grid", "compare"):
        controller.setViewMode(mode)
        pump(150)
    controller.setThemeMode("dark")
    pump(100)
    dialog = window.findChild(QObject, "confirmDialog")
    assert dialog is not None
    controller.removeMarked(True)
    wait_for(lambda: controller.page == "done")
    pump(200)
    controller.newScan()
    pump(200)

    image = window.grabWindow()
    assert image.width() > 0
    assert warnings == []
    controller.shutdown()
    # Tear the QML scene down before the backend it binds to.
    engine.deleteLater()
    del window, engine
    pump(100)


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
