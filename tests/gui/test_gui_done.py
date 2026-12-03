"""The done screen: empty folders, Undo, and the removal summary with export."""

import json
import os

from PySide6.QtCore import QUrl

from .helpers import click, find, pump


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
    assert find(window, "doneFolders").property("text") == "4 empty folders removed"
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
    assert controller.exportRemovalLog(QUrl.fromLocalFile(str(out / "r.html")).toString(), "html")
    html = (out / "r.html").read_text()
    assert "<style" in html and files["copy"] in html and "<script" not in html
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
