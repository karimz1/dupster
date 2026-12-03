"""Clickable steps, the filter summary in Review, and the always-visible Start button."""

import os

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QWindow
from PySide6.QtTest import QTest

from .helpers import click, find, pump


def _scan(qtbot, window, controller):
    click(window, find(window, "startScanButton"))
    qtbot.waitUntil(lambda: controller.page == "results", timeout=20_000)
    pump(800)  # let the page transition settle before clicking inside it


def _step(window, page):
    return find(window, f"step_{page}")


def _reachable(window, page) -> bool:
    return bool(_step(window, page).property("reachable"))


def test_steps_are_clickable_only_when_reachable(qtbot, make_ui, library):
    root, _ = library
    controller, window, warnings = make_ui(root)
    assert controller.page == "start"
    assert not _reachable(window, "start")  # it is the current step
    assert _reachable(window, "scan")  # a folder is chosen: the scan can start
    assert not _reachable(window, "results") and not _reachable(window, "done")

    click(window, _step(window, "results"))  # disabled: nothing happens
    assert controller.page == "start"

    click(window, _step(window, "scan"))
    qtbot.waitUntil(lambda: controller.page == "results", timeout=20_000)
    pump(200)
    groups = controller.groupCount
    assert groups > 0

    # Back to the folder: results are kept and Review stays one click away.
    click(window, _step(window, "start"))
    pump(200)
    assert controller.page == "start"
    assert _reachable(window, "results")
    assert find(window, "backToResultsButton") is not None
    click(window, _step(window, "results"))
    pump(200)
    assert controller.page == "results" and controller.groupCount == groups

    # Changing a filter on the start page makes the old results stale.
    click(window, _step(window, "start"))
    pump(800)  # page transition
    tile = find(window, "kindTile_image")
    click(window, tile)
    qtbot.waitUntil(lambda: controller.scanKind == "image", timeout=5_000)
    pump(100)
    assert not _reachable(window, "results")
    assert find(window, "backToResultsButton") is None
    assert warnings == []


def test_steps_work_from_the_keyboard_and_have_accessible_names(qtbot, make_ui, library):
    root, _ = library
    controller, window, warnings = make_ui(root)
    _scan(qtbot, window, controller)

    step = _step(window, "start")
    assert step.property("activeFocusOnTab")
    assert not _step(window, "done").property("activeFocusOnTab")
    step.forceActiveFocus()
    pump(50)
    QTest.keyClick(window, Qt.Key.Key_Return)
    pump(200)
    assert controller.page == "start"

    QTest.keyClick(window, Qt.Key.Key_3, Qt.KeyboardModifier.AltModifier)  # Alt+3 → Review
    pump(200)
    assert controller.page == "results"
    QTest.keyClick(window, Qt.Key.Key_4, Qt.KeyboardModifier.AltModifier)  # Done: not yet
    pump(200)
    assert controller.page == "results"
    assert warnings == []


def test_scan_step_rescans_and_asks_first_when_files_were_picked_by_hand(qtbot, make_ui, library):
    root, _ = library
    controller, window, _ = make_ui(root)
    _scan(qtbot, window, controller)
    assert not controller.selectionEdited  # the automatic pick does not count

    group = controller.groups.groups[0]
    controller.toggleMark(group.files[0].path)
    pump(100)
    assert controller.selectionEdited

    click(window, _step(window, "scan"))
    pump(300)
    dialog = find(window, "rescanConfirm", visible_only=False)
    assert dialog.property("opened")
    click(window, find(window, "rescanCancelButton"))
    pump(250)
    assert controller.page == "results" and controller.selectionEdited

    click(window, _step(window, "scan"))
    pump(300)
    click(window, find(window, "rescanConfirmButton"))
    qtbot.waitUntil(lambda: controller.page == "results" and not controller._busy(), timeout=20_000)
    pump(200)
    assert not controller.selectionEdited


def test_review_shows_the_applied_filters_as_chips(qtbot, make_ui, library):
    root, _ = library
    controller, window, warnings = make_ui(root)
    _scan(qtbot, window, controller)
    assert find(window, "filterSummary") is not None
    assert os.path.basename(str(root)) in find(window, "filterChip_folder").property("label")
    assert find(window, "filterChip_kind").property("label") == "All file types"
    assert find(window, "filterChip_size").property("label") == "Files of any size"
    assert find(window, "filterChip_hidden").property("label") == "Hidden files skipped"

    # The folder chip leads back to the folder step.
    click(window, find(window, "filterChip_folder"))
    pump(200)
    assert controller.page == "start"
    assert warnings == []


def _change_filters(window, kind):
    click(window, find(window, "changeFiltersButton"))
    pump(300)
    dialog = find(window, "scanOptionsDialog", visible_only=False)
    assert dialog.property("opened")
    apply = find(window, "filtersApplyButton")
    assert not apply.property("enabled")  # nothing changed yet
    click(window, find(window, f"kindTile_{kind}"))
    pump(100)
    assert apply.property("enabled")
    click(window, apply)
    pump(300)
    return dialog


def test_changing_filters_in_review_starts_a_new_scan(qtbot, make_ui, library):
    root, _ = library
    controller, window, warnings = make_ui(root)
    _scan(qtbot, window, controller)
    assert controller.groupCount == 2

    _change_filters(window, "image")  # nothing picked by hand: no question asked
    qtbot.waitUntil(lambda: controller.page == "results" and not controller._busy(), timeout=20_000)
    pump(300)
    assert controller.scanKind == "image"
    assert controller.appliedSetup["kind"] == "image"
    assert controller.groupCount == 1
    assert find(window, "filterChip_kind").property("label") == "Photos"
    assert warnings == []


def test_changing_filters_asks_first_when_files_were_picked_by_hand(qtbot, make_ui, library):
    root, _ = library
    controller, window, _ = make_ui(root)
    _scan(qtbot, window, controller)
    controller.toggleMark(controller.groups.groups[0].files[0].path)
    pump(100)

    _change_filters(window, "image")
    confirm = find(window, "resultsRescanConfirm", visible_only=False)
    assert confirm.property("opened")
    click(window, find(window, "rescanCancelButton"))
    pump(250)
    assert controller.appliedSetup["kind"] == "all" and controller.groupCount == 2

    _change_filters(window, "image")
    click(window, find(window, "rescanConfirmButton"))
    qtbot.waitUntil(
        lambda: controller.page == "results"
        and not controller._busy()
        and controller.appliedSetup["kind"] == "image",
        timeout=20_000,
    )
    assert controller.groupCount == 1


def _inside_window(window, item) -> bool:
    top_left = item.mapToScene(QPointF(0, 0))
    return (
        item.isVisible()
        and top_left.y() >= 0
        and top_left.y() + item.height() <= window.height()
        and top_left.x() >= 0
        and top_left.x() + item.width() <= window.width()
    )


def test_start_button_is_visible_without_scrolling(qtbot, make_ui, library):
    root, _ = library
    controller, window, warnings = make_ui(root)
    for width, height in ((1280, 800), (1024, 768)):
        window.resize(width, height)
        pump(300)
        assert (window.width(), window.height()) == (width, height)
        scroller = find(window, "startScroller")
        # The whole start screen fits: nothing to scroll on the main path.
        assert scroller.property("contentHeight") <= scroller.height() + 1, (width, height)
        assert _inside_window(window, find(window, "startActionBar"))
        assert _inside_window(window, find(window, "startScanButton"))
        assert _inside_window(window, find(window, "readyStartButton"))
        assert _inside_window(window, find(window, "startOptions"))

    # Small windows scroll, with a scrollbar you can see, but the button stays put.
    window.resize(800, 600)
    pump(300)
    scroller = find(window, "startScroller")
    assert scroller.property("contentHeight") > scroller.height()
    bar = find(window, "startScrollBar")
    assert bar is not None and bar.property("needed") and bar.isVisible()
    assert bar.width() >= 10
    assert _inside_window(window, find(window, "startScanButton"))

    click(window, find(window, "readyStartButton"))
    qtbot.waitUntil(lambda: controller.page == "results", timeout=20_000)
    assert warnings == []


def test_window_opens_maximized_and_remembers_its_state(qtbot, make_ui, library, settings):
    root, _ = library
    settings.remove("window/maximized")  # a first start
    controller, window, warnings = make_ui(root)
    assert controller.startMaximized
    pump(200)
    assert window.visibility() == QWindow.Visibility.Maximized
    assert window.visibility() != QWindow.Visibility.FullScreen

    controller.rememberWindow(False, 1100, 720)
    assert not controller.startMaximized
    assert (controller.windowSize.width(), controller.windowSize.height()) == (1100, 720)
    controller.rememberWindow(True, 1100, 720)
    assert controller.startMaximized
    assert warnings == []
