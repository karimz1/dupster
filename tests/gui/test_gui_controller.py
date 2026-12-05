import os

from .helpers import pump, wait_for


def make_controller(qapp, settings, folder):
    from dupster.ui.gui.controller import Controller

    controller = Controller(folder=str(folder), settings=settings)
    trashed = []

    def fake_trash(path):
        trashed.append(path)
        os.remove(path)

    controller.trash_fn = fake_trash
    return controller, trashed


def scan(controller):
    controller.startScan()
    assert controller.page == "scan"
    wait_for(lambda: controller.page == "results")


def test_scan_groups_and_preselects_all_but_the_oldest(qapp, settings, library):
    root, files = library
    controller, _ = make_controller(qapp, settings, root)
    scan(controller)

    assert controller.groupCount == 2  # hidden .cache copies are skipped by default
    assert controller.duplicateFileCount == 3
    assert controller.activeRule == "oldest"
    marked = set(controller._marked)
    assert marked == {files["backup"], files["copy"], files["doc_copy"]}
    photo_size = os.path.getsize(files["original"])
    assert controller.markedBytes == 2 * photo_size + 9_005
    assert controller.recentFolders[0]["path"] == str(root)


def test_hidden_files_can_be_included(qapp, settings, library):
    root, _ = library
    controller, _ = make_controller(qapp, settings, root)
    controller.setSkipHidden(False)
    scan(controller)
    assert controller.groupCount == 3


def test_kind_filter_limits_the_scan(qapp, settings, library):
    root, _ = library
    controller, _ = make_controller(qapp, settings, root)
    controller.setScanKind("document")
    scan(controller)
    assert controller.groupCount == 1
    assert controller.currentGroupInfo["kind"] == "document"


def test_last_copy_can_never_be_marked(qapp, settings, library):
    root, files = library
    controller, _ = make_controller(qapp, settings, root)
    toasts = []
    controller.toast.connect(lambda msg, tone: toasts.append(msg))
    scan(controller)
    controller.toggleMark(files["original"])
    pump()
    assert files["original"] not in controller._marked
    assert toasts and "always kept" in toasts[0]

    controller.keepOnly(files["copy"])
    assert files["copy"] not in controller._marked
    assert {files["original"], files["backup"]} <= controller._marked
    assert controller.activeRule == ""


def test_rules_filters_and_views(qapp, settings, library):
    root, files = library
    controller, _ = make_controller(qapp, settings, root)
    scan(controller)

    controller.applyRule("newest")
    assert files["original"] in controller._marked and files["copy"] not in controller._marked
    controller.applyRule("shortest_path")
    assert files["backup"] not in controller._marked
    controller.applyRule("none")
    assert controller.markedCount == 0

    controller.setFilterKind("image")
    assert controller.visibleGroupCount == 1
    controller.setFilterKind("all")
    controller.setFilterText("tax")
    assert controller.visibleGroupCount == 1
    assert controller.currentGroupInfo["kind"] == "document"
    controller.setFilterText("")
    controller.setSortMode("name")
    assert controller.groups.visible[0].title == "IMG_1.jpg"

    controller.selectFile(files["copy"])
    preview = controller.preview
    assert preview["name"] == "IMG_1 (1).jpg" and preview["copies"] == 3
    for mode in ("grid", "compare", "list"):
        controller.setViewMode(mode)
        assert controller.viewMode == mode


def test_ignored_group_stays_out_of_cleanup_and_can_be_included_again(qapp, settings, library):
    from dupster.ui.gui.models import GuiFile, GuiGroup

    root, files = library
    controller, trashed = make_controller(qapp, settings, root)
    photos = {files["original"], files["backup"], files["copy"]}
    groups = []
    for index, paths in enumerate((sorted(photos), [files["doc"], files["doc_copy"]]), 1):
        copies = [GuiFile(path, os.path.getsize(path), os.path.getmtime(path)) for path in paths]
        groups.append(GuiGroup(index, str(index), copies[0].size, copies))
    controller.load_groups(groups)
    controller.selectFile(files["copy"])
    group = controller.currentGroup

    controller.toggleGroupIgnored(group)
    assert controller.selectionEdited
    assert controller.markedCount == 1
    assert not controller.preview["canMark"]
    assert not any(file["canMark"] for file in controller.currentFiles)
    controller.toggleGroupCollapsed(group)
    controller.toggleMark(files["copy"])
    controller.keepOnly(files["original"])
    controller.setSortMode("name")
    controller.applyRule("newest")
    assert photos.isdisjoint(controller._marked)

    controller.toggleGroupIgnored(group)
    assert controller.preview["canMark"]
    assert photos.isdisjoint(controller._marked)
    controller.toggleMark(files["copy"])
    assert files["copy"] in controller._marked
    controller.toggleGroupIgnored(group)

    controller.removeMarked()
    wait_for(lambda: controller.page == "done")
    assert trashed == [files["doc"]]
    assert all(os.path.exists(path) for path in photos)


def test_the_desktop_app_has_no_dry_run(qapp, settings, library):
    root, _ = library
    controller, _ = make_controller(qapp, settings, root)
    scan(controller)
    controller.removeMarked()
    wait_for(lambda: controller.page == "done")
    assert "dryRun" not in controller.lastReport


def test_move_to_trash_keeps_one_copy_and_updates_results(qapp, settings, library):
    root, files = library
    controller, trashed = make_controller(qapp, settings, root)
    scan(controller)
    controller.removeMarked()
    wait_for(lambda: controller.page == "done")
    assert sorted(trashed) == sorted([files["backup"], files["copy"], files["doc_copy"]])
    assert os.path.exists(files["original"]) and os.path.exists(files["doc"])
    assert controller.lastReport["removed"] == 3
    assert controller.groupCount == 0
    controller.newScan()
    assert controller.page == "start"


def test_cancel_returns_to_start(qapp, settings, library):
    root, _ = library
    controller, _ = make_controller(qapp, settings, root)
    controller.startScan()
    controller.cancelScan()
    assert controller.page == "start"
    pump(300)
    assert controller.page == "start"


def test_qt_trash_moves_into_the_freedesktop_trash(qapp, tmp_path, monkeypatch):
    import sys

    import pytest

    if not sys.platform.startswith("linux"):
        pytest.skip("checks the freedesktop Trash layout")
    from dupster.ui.gui.controller import qt_trash

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("HOME", str(tmp_path))
    victim = tmp_path / "victim.txt"
    victim.write_text("bye")
    location = qt_trash(str(victim))
    assert not victim.exists()
    trashed = tmp_path / "data" / "Trash" / "files" / "victim.txt"
    info = tmp_path / "data" / "Trash" / "info" / "victim.txt.trashinfo"
    assert location == str(trashed) and trashed.exists() and info.exists()

    # "Free up space now" finds exactly that file again and deletes it for good.
    from dupster.application.cleanup import TrashedFile, purge_trashed

    other = tmp_path / "data" / "Trash" / "files" / "not-ours.txt"
    other.write_text("someone else's")
    st = trashed.stat()
    entry = TrashedFile(str(victim), location, st.st_size, st.st_dev, st.st_ino, st.st_mtime_ns)
    report = purge_trashed([entry])
    assert report.removed == [str(victim)] and report.bytes_freed == 3
    assert not trashed.exists() and not info.exists()
    assert other.exists()
