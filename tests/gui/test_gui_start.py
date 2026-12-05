"""Start screen: the Recent list scrolls, clears with undo, and narrow windows fit."""

import pytest

pytest.importorskip("PySide6.QtQuick")

from .helpers import click, find, find_all, pump, wait_for  # noqa: E402


def _folders(tmp_path, n):
    out = []
    for i in range(n):
        folder = tmp_path / f"folder-{i:02d}"
        folder.mkdir()
        out.append(folder)
    return out


def _wheel(window, item, dy=-120, times=10):
    from PySide6.QtCore import QPoint, QPointF, Qt
    from PySide6.QtGui import QGuiApplication, QWheelEvent

    pos = item.mapToScene(QPointF(item.width() / 2, item.height() / 2))
    for _ in range(times):
        event = QWheelEvent(
            pos,
            window.mapToGlobal(pos.toPoint()),
            QPoint(0, 0),
            QPoint(0, dy),
            Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier,
            Qt.ScrollPhase.NoScrollPhase,
            False,
        )
        QGuiApplication.sendEvent(window, event)
        pump(30)


def test_recent_list_scrolls_and_shows_many_folders(make_ui, tmp_path):
    controller, window, warnings = make_ui()
    for folder in _folders(tmp_path, 14):
        controller._recent_store.add(str(folder))
    controller.setupChanged.emit()
    pump(150)

    recent = find(window, "recentList")
    assert recent.property("count") == 14
    assert recent.property("clip") is True
    assert recent.property("contentHeight") > recent.height() + 50, "list should need scrolling"
    assert recent.height() < 400, "the list has a bounded height"
    _wheel(window, recent)
    pump(200)
    assert recent.property("contentY") > 20, "mouse wheel scrolls the list"
    assert not [w for w in warnings if "StartPage" in w], warnings


def test_clear_recent_and_undo(make_ui, tmp_path):
    controller, window, _ = make_ui()
    for folder in _folders(tmp_path, 3):
        controller._recent_store.add(str(folder))
    controller.setupChanged.emit()
    pump(100)
    assert find(window, "recentList").property("count") == 3

    click(window, find(window, "clearRecentButton"))
    pump(150)
    assert controller.recentFolders == []
    assert find(window, "recentList", visible_only=False).property("count") == 0
    undo = find(window, "toastUndo")
    assert undo is not None, "a snackbar offers Undo"
    click(window, undo)
    pump(150)
    assert len(controller.recentFolders) == 3
    assert find(window, "recentList").property("count") == 3


def test_remove_one_recent_folder_and_missing_folders(make_ui, tmp_path):
    controller, window, _ = make_ui()
    keep, drop, gone = _folders(tmp_path, 3)
    for folder in (keep, drop, gone):
        controller._recent_store.add(str(folder))
    gone.rmdir()
    controller.setupChanged.emit()
    pump(100)

    by_path = {r["path"]: r for r in controller.recentFolders}
    assert by_path[str(gone)]["exists"] is False

    rows = find_all(window, "recentRow")
    row = next(r for r in rows if r.property("path") == str(drop))
    from PySide6.QtCore import QPointF
    from PySide6.QtTest import QTest

    QTest.mouseMove(window, row.mapToScene(QPointF(row.width() / 2, row.height() / 2)).toPoint())
    pump(100)
    buttons = [b for b in find_all(window, "removeRecentButton") if b.property("path") == str(drop)]
    assert buttons, "the x shows on hover"
    click(window, buttons[0])
    wait_for(lambda: str(drop) not in {r["path"] for r in controller.recentFolders})
    assert {r["path"] for r in controller.recentFolders} == {str(keep), str(gone)}

    # Picking a missing folder does not start a scan.
    row = next(r for r in find_all(window, "recentRow") if r.property("path") == str(gone))
    click(window, row)
    assert controller.folder != str(gone)


@pytest.mark.parametrize("width", [820, 1000])
def test_start_page_fits_narrow_windows(make_ui, tmp_path, width):
    controller, window, _ = make_ui()
    for folder in _folders(tmp_path, 4):
        controller._recent_store.add(str(folder))
    controller.setupChanged.emit()
    window.setWidth(width)
    window.setHeight(700)
    pump(200)
    for name in ("startTitle", "startScanButton", "recentList"):
        item = find(window, name)
        assert item is not None, name
        from PySide6.QtCore import QPointF

        right = item.mapToScene(QPointF(item.width(), 0)).x()
        assert right <= width + 1, f"{name} is cut off at {width}px ({right})"
    scroller = find(window, "startScroller")
    assert scroller.property("contentWidth") <= width + 1


def test_interface_scale_applies_live_and_dropdown_scrolls_in_light_mode(make_ui, settings):
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtTest import QTest

    settings.setValue("theme", "light")
    controller, window, warnings = make_ui(fetch=lambda _url: b"[]")
    window.resize(1000, 640)
    pump()
    settings_button = find(window, "settingsButton")
    click(window, settings_button)
    wait_for(lambda: find(window, "settingsDialog").property("opened"))
    click(window, find(window, "themePicker"))
    click(window, find(window, "themePickerOption_2"))
    assert controller.themeMode == "dark"
    click(window, find(window, "themePicker"))
    click(window, find(window, "themePickerOption_1"))
    assert controller.themeMode == "light"
    assert find(window, "languagePicker") is not None
    click(window, find(window, "autoUpdateCheck"))
    assert not controller.updater.enabled
    click(window, find(window, "checkUpdatesButton"))
    wait_for(lambda: controller.updater.state == "current")
    selector = find(window, "interfaceScaleSelector")
    click(window, selector)

    scrollbar = find(window, "interfaceScaleSelectorScrollBar")
    assert scrollbar.property("needed")
    options = find(window, "interfaceScaleSelectorOptions")
    assert options.property("currentItem").property("selected")
    _wheel(window, options, times=3)
    assert options.property("contentY") > 0

    QTest.keyClick(window, Qt.Key.Key_End)
    QTest.keyClick(window, Qt.Key.Key_Return)
    wait_for(lambda: controller.uiScale == 300)
    scene_width = settings_button.mapToScene(QPointF(settings_button.width(), 0)).x()
    scene_width -= settings_button.mapToScene(QPointF(0, 0)).x()
    assert scene_width == pytest.approx(settings_button.width() * 3)
    assert settings.value("appearance/uiScale", type=int) == 300

    window.resize(800, 480)
    pump(150)
    center = selector.mapToScene(QPointF(selector.width() / 2, selector.height() / 2))
    assert 0 < center.x() < window.width()
    assert 0 < center.y() < window.height()
    click(window, selector)
    QTest.keyClick(window, Qt.Key.Key_Home)
    QTest.keyClick(window, Qt.Key.Key_Return)
    wait_for(lambda: controller.uiScale == 75)
    assert not warnings
