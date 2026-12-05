from PySide6.QtCore import QObject

from .helpers import click, find, pump, type_text, wait_for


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
    assert window.findChild(QObject, "settingsDialog") is not None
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


def test_review_focus_expands_the_same_list_and_keeps_actions(make_ui, tmp_path, desktop):
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtTest import QTest

    from dupster.ui.gui.models import GuiFile, GuiGroup

    controller, window, warnings = make_ui()
    files = [GuiFile(str(tmp_path / f"copy-{i:02}.bin"), 2048, i) for i in range(24)]
    controller.load_groups([GuiGroup(1, "abcd", 2048, files)])
    controller.setViewMode("list")
    controller._set_page("results")
    window.resize(900, 600)
    wait_for(lambda: not find(window, "pageStack").property("busy"))
    results = find(window, "resultsList")
    overview_height = results.height()

    click(window, find(window, "toggleResultsFocus"))
    wait_for(lambda: window.property("resultsFocused"))
    assert find(window, "resultsList") is results
    assert results.height() > overview_height
    assert find(window, "resultsTitle") is None
    assert find(window, "resultPreviewPane") is None
    assert find(window, "settingsButton") is None
    click(window, find(window, "focusRepoButton"))
    assert desktop.urls == ["https://github.com/karimz1/dupster"]
    assert find(window, "autoSelectButton") is not None
    assert find(window, "moveToTrashButton").property("enabled")
    assert (
        results.mapToScene(QPointF(0, results.height())).y()
        <= find(window, "resultsActionBar").mapToScene(QPointF()).y()
    )

    marked = controller.markedCount
    click(window, find(window, "markResultFile_" + files[1].path))
    assert controller.markedCount == marked - 1
    click(window, find(window, "viewMode_compare"))
    assert controller.viewMode == "compare"
    click(window, find(window, "viewMode_list"))
    assert find(window, "resultsList") is results
    click(window, find(window, "moveToTrashButton"))
    wait_for(lambda: find(window, "confirmDialog").property("opened"))
    QTest.keyClick(window, Qt.Key.Key_Escape)
    wait_for(lambda: find(window, "confirmDialog") is None)
    assert window.property("resultsFocused")
    click(window, find(window, "toggleResultsFocus"))
    assert not window.property("resultsFocused")
    assert controller.markedCount == marked - 1
    assert find(window, "resultPreviewPane") is not None
    QTest.keyClick(window, Qt.Key.Key_F6)
    assert window.property("resultsFocused")
    QTest.keyClick(window, Qt.Key.Key_Escape)
    assert not window.property("resultsFocused")

    window.resize(800, 480)
    for scale, view_button in ((200, "viewMode_list"), (300, "focusViewMode")):
        controller.setUiScale(scale)
        pump(150)
        click(window, find(window, "toggleResultsFocus"))
        assert window.property("resultsFocused")
        for name in (
            "toggleResultsFocus",
            "focusRepoButton",
            view_button,
            "moveToTrashButton",
            "searchBox",
            "focusKindFilter",
            "extensionFilter",
        ):
            item = find(window, name)
            center = item.mapToScene(QPointF(item.width() / 2, item.height() / 2))
            assert 0 < center.x() < window.width(), (scale, name)
            assert 0 < center.y() < window.height(), (scale, name)
        assert find(window, "searchBox").width() >= 48
        assert results.height() >= 40
        click(window, find(window, "toggleResultsFocus"))
        assert not window.property("resultsFocused")
    assert warnings == []


def test_file_action_keeps_that_copy_and_updates_the_group_count(make_ui, tmp_path):
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtTest import QTest

    from dupster.ui.gui.models import GuiFile, GuiGroup

    controller, window, warnings = make_ui()
    files = [GuiFile(str(tmp_path / f"copy-{i:02}.bin"), 2048, i) for i in range(80)]
    controller.load_groups([GuiGroup(1, "abcd", 2048, files)])
    controller.applyRule("none")
    controller.setViewMode("list")
    controller._set_page("results")
    wait_for(lambda: not find(window, "pageStack").property("busy"))
    click(window, find(window, "toggleResultsFocus"))

    count = find(window, "groupMarkedCount_1")
    assert count.property("text") == "0 of 80 marked for removal"
    chosen = files[1].path
    row = find(window, "resultFile_" + chosen)
    actions = find(window, "fileActions_" + chosen)
    assert actions.opacity() == 0
    center = row.mapToScene(QPointF(row.width() / 2, row.height() / 2)).toPoint()
    QTest.mouseMove(window, center)
    wait_for(lambda: actions.opacity() == 1)
    click(window, actions)
    click(window, find(window, "fileActionKeepOnly"))

    assert controller.markedCount == 79
    assert controller._marked == {file.path for file in files if file.path != chosen}
    assert count.property("text") == "79 of 80 marked for removal"

    click(window, find(window, "ignoreGroup_1"))
    assert count.property("text") == "0 of 80 marked for removal"
    click(window, find(window, "collapseGroup_1"))
    row = find(window, "resultFile_" + chosen)
    center = row.mapToScene(QPointF(row.width() / 2, row.height() / 2)).toPoint()
    QTest.mouseClick(window, Qt.MouseButton.RightButton, Qt.KeyboardModifier.NoModifier, center)
    wait_for(lambda: find(window, "fileActionKeepOnly") is not None)
    assert not find(window, "fileActionKeepOnly").isEnabled()
    assert warnings == []


def test_review_focus_keeps_search_and_extension_filters(make_ui, tmp_path):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    from dupster.ui.gui.models import GuiFile, GuiGroup

    controller, window, warnings = make_ui()
    documents = [GuiFile(str(tmp_path / name), 2048, 1) for name in ("notes.txt", "copy.txt")]
    binaries = [GuiFile(str(tmp_path / name), 2048, 1) for name in ("a.bin", "b.bin")]
    controller.load_groups(
        [GuiGroup(1, "abcd", 2048, documents), GuiGroup(2, "ef01", 2048, binaries)]
    )
    controller._set_page("results")
    window.resize(900, 600)
    wait_for(lambda: not find(window, "pageStack").property("busy"))

    search = find(window, "searchBox")
    extensions = find(window, "extensionFilter")
    click(window, find(window, "toggleResultsFocus"))
    assert find(window, "searchBox") is search
    assert find(window, "extensionFilter") is extensions
    click(window, search)
    type_text(window, "notes")
    assert controller.filterText == "notes"
    assert controller.visibleGroupCount == 1

    click(window, extensions)
    click(window, find(window, "extensionOption_.txt"))
    assert controller.filterExtensions == [".bin"]
    assert controller.visibleGroupCount == 0
    QTest.keyClick(window, Qt.Key.Key_Escape)
    wait_for(lambda: find(window, "extensionOption_.txt") is None)
    assert window.property("resultsFocused")
    click(window, find(window, "toggleResultsFocus"))
    assert search.property("text") == "notes"
    assert controller.filterExtensions == [".bin"]

    click(window, find(window, "toggleResultsFocus"))
    click(window, find(window, "focusKindFilter"))
    click(window, find(window, "menuItem_document"))
    assert controller.filterKind == "document"
    assert controller.visibleGroupCount == 1
    assert warnings == []


def test_review_can_fold_visible_groups_and_jump_between_them(make_ui, tmp_path):
    from PySide6.QtCore import QPointF

    from dupster.ui.gui.models import GuiFile, GuiGroup

    controller, window, warnings = make_ui()
    groups = []
    for index in range(1, 4):
        copies = [
            GuiFile(str(tmp_path / f"group-{index}-copy-{i}.bin"), 2048, i) for i in range(12)
        ]
        groups.append(GuiGroup(index, str(index), 2048, copies))
    controller.load_groups(groups)
    controller.setViewMode("list")
    controller._set_page("results")
    window.resize(900, 600)
    wait_for(lambda: not find(window, "pageStack").property("busy"))
    click(window, find(window, "toggleResultsFocus"))

    results = find(window, "resultsList")
    previous = find(window, "previousResultGroup")
    following = find(window, "nextResultGroup")
    assert not previous.isEnabled()
    click(window, following)
    assert controller.currentGroup == 2
    header = find(window, "collapseGroup_2")
    relative_y = header.mapToItem(results, QPointF()).y()
    assert 0 <= relative_y < 60
    click(window, following)
    assert controller.currentGroup == 3
    assert not following.isEnabled()
    click(window, previous)
    assert controller.currentGroup == 2

    marked = set(controller._marked)
    fold = find(window, "collapseAllResultsGroups")
    click(window, fold)
    assert controller.groups.allVisibleCollapsed
    assert fold.property("tip") == "Expand all groups"
    assert find(window, "resultFile_" + groups[1].files[0].path) is None

    controller.setFilterText("group-2")
    assert controller.visibleGroupCount == 1
    assert not previous.isEnabled() and not following.isEnabled()
    click(window, fold)
    assert not controller.groups.allVisibleCollapsed
    assert [group.collapsed for group in groups] == [True, False, True]
    controller.setFilterText("")
    click(window, fold)
    click(window, fold)
    assert not any(group.collapsed for group in groups)
    assert controller._marked == marked
    assert warnings == []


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
