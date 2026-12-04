"""The done screen: empty folders, Undo, and the removal summary with export."""

import json
import os

import pytest
from PySide6.QtCore import QMetaObject, Qt, QUrl
from PySide6.QtTest import QTest

from dupster.application import cleanup
from dupster.ui.gui import controller as gui_controller

from .helpers import click, find, find_all, pump


def _remove(qtbot, window, controller, *, empty_folders=False):
    controller.startScan()
    qtbot.waitUntil(lambda: controller.page == "results", timeout=20_000)
    pump(800)  # let the action bar slide in
    click(window, find(window, "moveToTrashButton"))
    pump(300)
    assert find(window, "dryRunCheck") is None  # no dry run in the desktop app
    check = find(window, "removeEmptyFoldersCheck")
    assert check is not None and check.property("checked") == controller.removeEmptyFolders
    if empty_folders != controller.removeEmptyFolders:
        click(window, check)
        pump(100)
    click(window, find(window, "confirmMoveButton"))
    qtbot.waitUntil(lambda: controller.page == "done", timeout=20_000)
    pump(300)


def test_empty_folders_option_is_off_by_default_and_remembered(qtbot, make_ui, library, settings):
    root, files = library
    controller, window, warnings = make_ui(root)
    assert not controller.removeEmptyFolders
    _remove(qtbot, window, controller)
    assert os.path.isdir(root / "Backup")  # left alone: the option was off
    assert find(window, "doneFolders") is None

    controller.setRemoveEmptyFolders(True)
    assert settings.value("removeEmptyFolders") in (True, "true")
    assert warnings == []


def test_folders_left_empty_go_to_the_trash_too(qtbot, make_ui, library, desktop):
    root, files = library
    (root / "Desktop" / ".DS_Store").write_bytes(b"junk")  # does not keep a folder alive
    controller, window, warnings = make_ui(root)
    _remove(qtbot, window, controller, empty_folders=True)
    assert controller.removeEmptyFolders  # remembered for next time

    for gone in ("Backup", "Downloads", os.path.join("Desktop", "deep"), "Desktop"):
        assert not os.path.exists(root / gone), gone
    assert root.is_dir()  # never the scanned folder itself
    assert (root / "Pictures").is_dir() and (root / ".cache").is_dir()
    assert controller.lastReport["folders"] == 4
    assert find(window, "doneFolders").property("text") == (
        f"4 empty folders moved to the {controller.trashName}"
    )
    assert warnings == []


def test_undo_puts_files_and_folders_back(qtbot, make_ui, library, desktop):
    root, files = library
    controller, window, warnings = make_ui(root)
    _remove(qtbot, window, controller, empty_folders=True)
    removed = [files["backup"], files["copy"], files["doc_copy"]]
    assert not any(os.path.exists(p) for p in removed)
    assert controller.canUndo

    click(window, find(window, "undoButton"))
    qtbot.waitUntil(lambda: controller.lastReport.get("undone"), timeout=20_000)
    pump(300)
    assert all(os.path.exists(p) for p in removed)
    assert controller.lastReport["restoredCount"] == 3
    assert not controller.canUndo
    assert find(window, "undoButton") is None
    assert not controller.resultsCurrent  # the results are out of date now
    assert find(window, "doneScanAgainButton") is not None
    assert {e["action"] for e in controller.removalLog} == {"restored"}
    assert warnings == []


def test_undo_reports_files_it_cannot_put_back(qtbot, make_ui, library, desktop):
    root, files = library
    controller, window, _ = make_ui(root)
    _remove(qtbot, window, controller)
    with open(files["backup"], "wb") as fh:  # something new took the name
        fh.write(b"new")
    os.remove(desktop.locations[desktop.trashed.index(files["copy"])])  # emptied from the Trash

    controller.undoRemoval()
    qtbot.waitUntil(lambda: controller.lastReport.get("undone"), timeout=20_000)
    pump(300)
    report = controller.lastReport
    assert report["restoredCount"] == 1 and report["restoreFailedCount"] == 2
    assert open(files["backup"], "rb").read() == b"new"  # never overwritten
    assert find(window, "undoProblems") is not None


def test_no_undo_after_freeing_up_space(qtbot, make_ui, library, desktop):
    root, _ = library
    controller, window, _ = make_ui(root)
    _remove(qtbot, window, controller)
    assert find(window, "undoButton") is not None
    controller.freeUpSpace()
    qtbot.waitUntil(lambda: controller.lastReport.get("purged"), timeout=20_000)
    pump(300)
    assert not controller.canUndo
    assert find(window, "undoButton") is None
    assert {e["action"] for e in controller.removalLog} == {"permanent"}


def test_removal_summary_lists_and_exports_every_file(qtbot, make_ui, library, tmp_path):
    root, files = library
    controller, window, warnings = make_ui(root)
    _remove(qtbot, window, controller, empty_folders=True)

    log = controller.removalLog
    by_path = {e["path"]: e for e in log if e["kind"] == "file"}
    assert set(by_path) == {files["backup"], files["copy"], files["doc_copy"]}
    entry = by_path[files["backup"]]
    assert entry["kept"] == controller.prettyPath(files["original"])
    assert len(entry["sha256"]) == 64 and entry["action"] == "trash"
    assert sum(e["kind"] == "folder" for e in log) == 4

    click(window, find(window, "showRemovedButton"))
    pump(300)
    assert find(window, "removalSummary", visible_only=False).property("opened")
    assert find(window, "saveHtmlButton") is not None

    out = tmp_path / "export"
    out.mkdir()
    assert controller.exportRemovalLog(QUrl.fromLocalFile(str(out / "r.json")).toString(), "json")
    data = json.loads((out / "r.json").read_text())
    assert {f["path"] for f in data["entries"]} >= set(by_path)
    html_report = out / ("scan-result-" * 7 + "summary.html")
    assert controller.exportRemovalLog(QUrl.fromLocalFile(str(html_report)).toString(), "html")
    html = html_report.read_text(encoding="utf-8")
    assert "<style" in html and files["copy"] in html and "<script" not in html
    qtbot.waitUntil(lambda: find(window, "toastClose") is not None)
    toast = find(window, "toast")
    message = find(window, "toastMessage")
    assert message.property("text").endswith(html_report.name)
    assert message.property("lineCount") > 1
    assert message.property("contentWidth") <= message.width()
    assert message.property("contentHeight") < toast.height()
    pump(3900)
    assert find(window, "toast") is not None
    click(window, find(window, "toastClose"))
    qtbot.waitUntil(lambda: find(window, "toast") is None)
    assert find(window, "removalSummary", visible_only=False).property("opened")

    assert controller.exportRemovalLog(QUrl.fromLocalFile(str(out / "r")).toString(), "txt")
    text = (out / "r.txt").read_text()
    assert files["doc_copy"] in text and entry["sha256"] in text

    # German labels in the exported page.
    controller.setLanguage("de")
    pump(100)
    controller.exportRemovalLog(QUrl.fromLocalFile(str(out / "de.html")).toString(), "html")
    assert 'lang="de"' in (out / "de.html").read_text()
    controller.setLanguage("en")
    pump(100)

    history = controller._recent_store.removal_history(100)
    assert len(history) >= 7
    assert warnings == []


def test_start_a_new_search_from_the_done_screen(qtbot, make_ui, library):
    root, _ = library
    controller, window, warnings = make_ui(root)
    _remove(qtbot, window, controller)
    button = find(window, "newSearchButton")
    assert button.property("text") == "Start a new search"
    click(window, button)
    pump(200)
    assert controller.page == "start"
    assert warnings == []


def test_free_up_space_also_deletes_the_trashed_folders(qtbot, make_ui, library, desktop):
    root, _ = library
    controller, window, _ = make_ui(root)
    _remove(qtbot, window, controller, empty_folders=True)
    assert controller.trashedCount == 3  # files only; the folders come along
    folders = [loc for loc in desktop.locations if os.path.isdir(loc)]
    assert len(folders) == 4
    controller.freeUpSpace()
    qtbot.waitUntil(lambda: controller.lastReport.get("purged"), timeout=20_000)
    assert controller.lastReport["purgedCount"] == 3
    assert controller.lastReport["purgedFolders"] == 4
    assert not any(os.path.exists(loc) for loc in desktop.locations)
    assert find(window, "purgeOpenTrashButton") is None
    assert find(window, "cleanupDetailsButton") is None


@pytest.mark.parametrize("explorer", ["explorer.exe", None])
def test_purge_shows_skipped_folders_and_offers_recycle_bin_when_available(
    qtbot, make_ui, library, desktop, monkeypatch, explorer
):
    monkeypatch.setattr(gui_controller, "_windows_explorer", lambda: explorer)
    root, _ = library
    controller, window, warnings = make_ui(root)
    _remove(qtbot, window, controller, empty_folders=True)

    denied = {
        location
        for original, location in zip(desktop.trashed, desktop.locations)
        if os.path.basename(original) in ("Backup", "Downloads")
    }
    assert len(denied) == 2
    rmtree = cleanup.shutil.rmtree

    def deny_folder_deletion(path, *args, **kwargs):
        if path in denied:
            error = PermissionError(f"Access denied: {path}")
            error.winerror = 5
            raise error
        return rmtree(path, *args, **kwargs)

    monkeypatch.setattr(cleanup.shutil, "rmtree", deny_folder_deletion)
    controller.freeUpSpace()
    qtbot.waitUntil(lambda: controller.lastReport.get("purged"), timeout=20_000)
    assert controller.lastReport["purgedCount"] == 3
    assert controller.lastReport["purgeFailedFolderCount"] == 2
    assert controller.lastReport["purgeFailedCount"] == 2
    assert find(window, "purgeWarningTitle").property("text") == (
        "2 folders skipped during permanent deletion"
    )
    assert find(window, "cleanupProblem") is None
    assert find(window, "purgeTrashHelp") is None
    assert find(window, "purgeOpenTrashButton") is None
    assert desktop.trash_opened == 0

    click(window, find(window, "cleanupDetailsButton"))
    qtbot.waitUntil(lambda: find(window, "cleanupDetailsDialog") is not None)
    scrollbar = find(window, "cleanupDetailsScrollBar", visible_only=False)
    assert not scrollbar.property("needed")
    assert {item.property("text") for item in find_all(window, "cleanupProblem")} == {
        "Backup  —  the system denied access",
        "Downloads  —  the system denied access",
    }
    help_text = find(window, "purgeTrashHelp")
    button = find(window, "purgeOpenTrashButton")
    if explorer:
        assert "permanently delete everything in it" in help_text.property("text")
        assert button.property("text") == "Open Recycle Bin"
        click(window, button)
        assert desktop.trash_opened == 1
    else:
        assert help_text is None and button is None
    click(window, find(window, "closeCleanupDetailsButton"))
    qtbot.waitUntil(lambda: find(window, "cleanupDetailsDialog") is None)
    assert all(os.path.isdir(path) for path in denied)
    assert warnings == []


def test_cleanup_details_scroll_to_the_last_of_many_mocked_failures(qtbot, make_ui, tmp_path):
    controller, window, warnings = make_ui(tmp_path)
    controller._report = cleanup.CleanupReport(
        mode=cleanup.RemovalMode.TRASH,
        dry_run=False,
        failed=[(str(tmp_path / f"move-{i:02}.txt"), "Could not move file") for i in range(55)],
    )
    controller._purge = cleanup.PurgeReport(
        failed=[
            (str(tmp_path / f"purge-{i:02}.txt"), cleanup.TRASH_ACCESS_DENIED) for i in range(60)
        ]
    )
    controller.removalChanged.emit()
    window.resize(800, 600)
    controller._set_page("done")
    qtbot.waitUntil(lambda: not find(window, "pageStack").property("busy"))

    assert find(window, "cleanupProblem") is None
    click(window, find(window, "cleanupDetailsButton"))
    qtbot.waitUntil(lambda: find(window, "cleanupDetailsList") is not None)
    entries = find(window, "cleanupDetailsList")
    assert entries.property("count") == 115
    assert entries.property("contentHeight") > entries.height()
    assert find(window, "cleanupDetailsScrollBar").property("needed")
    assert find(window, "cleanupProblemStage").property("text") == "Permanent deletion"

    assert QMetaObject.invokeMethod(entries, "positionViewAtEnd")
    qtbot.waitUntil(lambda: entries.property("atYEnd"))
    assert any(
        item.property("text").startswith("move-54.txt")
        for item in find_all(window, "cleanupProblem")
    )
    QTest.keyClick(window, Qt.Key.Key_Escape)
    qtbot.waitUntil(lambda: find(window, "cleanupDetailsDialog") is None)
    click(window, find(window, "cleanupDetailsButton"))
    qtbot.waitUntil(lambda: find(window, "cleanupDetailsList") is not None)
    assert find(window, "cleanupDetailsList").property("atYBeginning")
    assert warnings == []
