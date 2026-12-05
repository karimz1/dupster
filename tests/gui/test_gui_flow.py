"""Drive the real QML window with mouse clicks: start → scan → review → Trash → done."""

import hashlib
import json
import os
from pathlib import Path

import pytest
from PySide6.QtCore import QPointF

from dupster.application import updates as up

from .helpers import click, find, find_all, pump, type_text, wait_for


def _write(p: Path, data: bytes, mtime: float) -> str:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    os.utime(p, (mtime, mtime))
    return str(p)


def _png(color: str, size=(120, 80)) -> bytes:
    import io

    from PIL import Image

    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, "PNG")
    return buf.getvalue()


@pytest.fixture()
def demo(tmp_path, qapp):
    """A small home folder: photos, a text file and an unpreviewable blob, each duplicated."""
    root = tmp_path / "home"
    photo, other_photo = _png("#38bdf8"), _png("#f97316", size=(90, 60))
    notes = ("# Shopping\n" + "- milk\n" * 400).encode()
    blob = os.urandom(20_000)
    paths = {
        "photo_old": _write(root / "Pictures" / "beach.png", photo, 1_000_000),
        "photo_mid": _write(root / "Backup" / "beach.png", photo, 2_000_000),
        "photo_new": _write(root / "Desktop" / "beach (1).png", photo, 3_000_000),
        "sunset": _write(root / "Pictures" / "sunset.png", other_photo, 1_000_000),
        "sunset_copy": _write(root / "Downloads" / "sunset.png", other_photo, 1_500_000),
        "notes": _write(root / "Documents" / "notes.md", notes, 1_000_000),
        "notes_copy": _write(root / "Downloads" / "notes.md", notes, 2_000_000),
        "blob": _write(root / "Documents" / "data.bin", blob, 1_000_000),
        "blob_copy": _write(root / "Backup" / "data.bin", blob, 2_000_000),
        "unique": _write(root / "Documents" / "unique.txt", b"only one", 1_000_000),
    }
    return root, paths


def _scan(qtbot, window, controller):
    click(window, find(window, "startScanButton"))
    stack = find(window, "pageStack")
    qtbot.waitUntil(
        lambda: controller.page == "results" and not stack.property("busy"), timeout=20_000
    )


def _group_for(controller, path):
    return next(g for g in controller.groups.groups if any(f.path == path for f in g.files))


def test_full_flow_with_real_clicks(qtbot, make_ui, demo, desktop):
    root, paths = demo
    controller, window, warnings = make_ui(root)

    # ----- start → scan → results
    assert controller.page == "start"
    _scan(qtbot, window, controller)
    assert len({g.digest for g in controller.groups.groups}) == 4
    assert controller.groupCount == 4
    assert controller.filesScanned >= 10

    # ----- view switching
    for mode in ("grid", "compare", "list"):
        click(window, find(window, f"viewMode_{mode}"))
        assert controller.viewMode == mode
        pump(150)

    # ----- filters and search
    click(window, find(window, "filter_image"))
    assert controller.filterKind == "image"
    assert controller.visibleGroupCount == 2
    click(window, find(window, "filter_all"))
    assert controller.visibleGroupCount == 4
    click(window, find(window, "searchBox"))
    type_text(window, "notes")
    assert controller.filterText == "notes"
    assert controller.visibleGroupCount == 1
    controller.setFilterText("")
    pump(100)
    assert controller.visibleGroupCount == 4

    # ----- auto-select: keep the newest; exactly one copy per group stays
    click(window, find(window, "autoSelectButton"))
    pump(250)
    click(window, find(window, "menuItem_newest"))
    assert controller.activeRule == "newest"
    for group in controller.groups.groups:
        kept = [f for f in group.files if f.path not in controller._marked]
        assert len(kept) == 1
        assert kept[0].mtime == max(f.mtime for f in group.files)
    assert controller.markedCount == 5

    # ----- confirm dialog
    click(window, find(window, "moveToTrashButton"))
    pump(300)
    dialog = find(window, "confirmDialog", visible_only=False)
    assert dialog.property("opened")
    hint = find(window, "confirmTrashHint")
    assert hint is not None
    hint_text = find(window, "trashHintText").property("text")
    assert controller.trashName in hint_text
    assert controller.formatSize(controller.markedBytes) in hint_text
    click(window, find(window, "confirmCancelButton"))
    pump(250)
    assert not dialog.property("opened")
    assert desktop.trashed == []

    # ----- move to Trash for real (through the fake Trash backend)
    marked = set(controller._marked)
    bytes_marked = controller.markedBytes
    click(window, find(window, "moveToTrashButton"))
    pump(300)
    click(window, find(window, "confirmMoveButton"))
    qtbot.waitUntil(lambda: controller.page == "done", timeout=20_000)
    stack = find(window, "pageStack")
    qtbot.waitUntil(lambda: not stack.property("busy") and not dialog.property("visible"))
    assert set(desktop.trashed) == marked
    assert all(os.path.exists(paths[k]) for k in ("photo_new", "sunset_copy", "notes_copy"))
    assert not os.path.exists(paths["photo_old"])

    # ----- done screen: plain-language Trash hint and "Open Trash"
    done_hint = find(window, "doneTrashHint")
    assert done_hint is not None
    text = find(window, "trashHintText").property("text")
    assert text == f"{controller.formatSize(bytes_marked)} are now in your {controller.trashName}."
    click(window, find(window, "openTrashButton"))
    assert desktop.trash_opened == 1

    # ----- step two: free up the space now, behind a "can't be undone" check
    assert controller.canFreeUpSpace
    unrelated = desktop.trash_dir / "someone-elses.jpg"
    unrelated.write_bytes(b"not from this scan")
    click(window, find(window, "freeUpSpaceButton"))
    pump(300)
    free_dialog = find(window, "freeSpaceDialog", visible_only=False)
    assert free_dialog.property("opened")
    assert find(window, "freeSpaceTitle").property("text") == "Delete 5 files for good?"
    click(window, find(window, "freeSpaceCancelButton"))
    pump(250)
    assert all(os.path.exists(t) for t in desktop.locations)  # cancel deletes nothing
    click(window, find(window, "freeUpSpaceButton"))
    pump(300)
    click(window, find(window, "freeSpaceConfirmButton"))
    qtbot.waitUntil(
        lambda: not controller.purging and controller.lastReport.get("purged"), timeout=20_000
    )
    pump(300)
    assert not any(os.path.exists(t) for t in desktop.locations)
    assert unrelated.exists()  # nothing else in the Trash is touched
    assert find(window, "doneTrashHint") is None
    freed = find(window, "freedText").property("text")
    assert freed == f"{controller.formatSize(bytes_marked)} freed by permanently deleting 5 files."
    assert warnings == []


def test_purge_shows_why_a_copy_was_skipped(qtbot, make_ui, demo, desktop):
    root, _ = demo
    controller, window, warnings = make_ui(root)
    _scan(qtbot, window, controller)
    controller.removeMarked()
    stack = find(window, "pageStack")
    qtbot.waitUntil(
        lambda: controller.page == "done" and not stack.property("busy"), timeout=20_000
    )
    missing, changed = desktop.locations[:2]
    os.remove(missing)
    with open(changed, "ab") as file:
        file.write(b"changed after trashing")

    controller.freeUpSpace()
    qtbot.waitUntil(lambda: controller.lastReport.get("purged"), timeout=20_000)
    click(window, find(window, "cleanupDetailsButton"))
    qtbot.waitUntil(lambda: find(window, "cleanupProblem") is not None)
    reason = find(window, "cleanupProblem").property("text")
    assert reason == f"{os.path.basename(desktop.trashed[1])}  —  changed in the meantime"
    assert controller.lastReport["purgeFailedCount"] == 1
    assert controller.lastReport["purgedCount"] == len(desktop.locations) - 2
    assert controller.trashedCount == 1
    assert os.path.exists(changed)
    assert warnings == []


def test_review_keeps_scroll_position_when_marking_and_selecting_files(qtbot, make_ui, tmp_path):
    root = tmp_path / "files"
    for group in range(3):
        for copy in range(12 if group == 2 else 2):
            path = root / f"group-{group}-copy-{copy:02}.txt"
            _write(path, bytes([group]) * 1000, 1_000_000 + copy)

    controller, window, warnings = make_ui(root)
    window.resize(1200, 740)
    _scan(qtbot, window, controller)
    controller.setSortMode("name")
    pump(150)

    results = find(window, "resultsList")
    assert results.property("contentHeight") > results.height()
    results.setProperty("contentY", results.property("contentHeight") - results.height() - 10)
    pump(150)
    offset = results.property("contentY")
    assert offset > 200

    path = str(root / "group-2-copy-10.txt")
    assert controller.currentPath != path and path in controller._marked
    click(window, find(window, f"markResultFile_{path}"))
    assert path not in controller._marked
    assert results.property("contentY") == pytest.approx(offset, abs=1)

    click(window, find(window, f"resultFile_{path}"), x_ratio=0.25)
    assert controller.currentPath == path
    assert results.property("contentY") == pytest.approx(offset, abs=1)
    assert warnings == []


def test_review_filters_extensions_from_photo_scan(qtbot, make_ui, tmp_path, desktop):
    root = tmp_path / "photos"
    png = _png("#38bdf8")
    _write(root / "original.png", png, 1_000_000)
    png_copy = _write(root / "copy.PNG", png, 2_000_000)
    mixed_copy = _write(root / "renamed.psd", png, 3_000_000)
    for extension, data in (
        ("tiff", _png("#f97316", size=(90, 60))),
        ("psd", _png("#16a34a", size=(150, 100))),
        ("mp4", b"video" * 1000),
    ):
        _write(root / f"original.{extension}", data, 1_000_000)
        _write(root / f"copy.{extension}", data, 2_000_000)
    _write(root / "unique.gif", b"unique image", 1_000_000)

    controller, window, warnings = make_ui(root)
    click(window, find(window, "kindTile_image"))
    _scan(qtbot, window, controller)
    assert controller.groupCount == controller.visibleGroupCount == 3
    assert find(window, "filter_image").property("selected")
    assert controller.markedCount == 4

    filter_box = find(window, "extensionFilter")
    click(window, filter_box)
    qtbot.waitUntil(lambda: find(window, "extensionOption_.png") is not None)
    option_names = ("all", ".png", ".psd", ".tiff")
    assert all(find(window, f"extensionOption_{name}").property("checked") for name in option_names)
    for extension in ("PNG", "mp4", "gif"):
        assert find(window, f"extensionOption_.{extension}") is None

    click(window, find(window, "extensionOption_all"))
    assert not any(
        find(window, f"extensionOption_{name}").property("checked") for name in option_names
    )
    assert controller.visibleGroupCount == controller.markedCount == 0
    assert not find(window, "moveToTrashButton").property("enabled")

    click(window, find(window, "extensionOption_.png"))
    assert filter_box.property("displayText") == "Custom · .png"
    assert find(window, "extensionOption_.png").property("checked")
    assert not find(window, "filter_image").property("selected")
    assert controller.appliedSetup["kind"] == "image"
    assert controller.visibleGroupCount == 1
    assert controller.markedCount == 1
    assert controller.markedPreview[0]["name"] == "copy.PNG"
    assert not next(f for f in controller.currentFiles if f["path"] == mixed_copy)["canMark"]

    click(window, find(window, "extensionOption_.psd"))
    assert filter_box.property("displayText") == "Custom · .png, .psd"
    assert find(window, "extensionOption_.png").property("checked")
    assert find(window, "extensionOption_.psd").property("checked")
    assert controller.visibleGroupCount == 2
    assert controller.markedCount == 3

    click(window, find(window, "extensionOption_.psd"))
    assert not find(window, "extensionOption_.psd").property("checked")
    assert controller.visibleGroupCount == 1
    assert controller.markedCount == 1

    click(window, find(window, "extensionOption_.png"))
    assert not find(window, "extensionOption_.png").property("checked")
    assert not find(window, "extensionOption_all").property("checked")
    assert controller.visibleGroupCount == 0

    click(window, find(window, "extensionOption_.tiff"))
    click(window, find(window, "extensionOption_all"))
    assert all(find(window, f"extensionOption_{name}").property("checked") for name in option_names)
    assert find(window, "filter_image").property("selected")
    assert controller.visibleGroupCount == 3
    assert controller.markedCount == 4
    click(window, find(window, "extensionOption_.tiff"))
    assert not find(window, "extensionOption_all").property("checked")
    assert controller.filterExtensions == [".png", ".psd"]
    click(window, find(window, "extensionOption_.tiff"))
    assert find(window, "extensionOption_all").property("checked")
    click(window, filter_box)

    window.resize(800, 600)
    pump(200)
    scroller = find(window, "resultsScroller")
    filter_bottom = filter_box.mapToItem(scroller, QPointF(0, filter_box.height())).y()
    overflow = max(0, filter_bottom + 8 - scroller.height())
    scroller.setProperty("contentY", scroller.property("contentY") + overflow)
    pump(100)
    click(window, filter_box)
    qtbot.waitUntil(lambda: find(window, "extensionOption_.png") is not None)
    click(window, find(window, "extensionOption_all"))
    click(window, find(window, "extensionOption_.png"))
    click(window, filter_box)
    assert controller.filterExtensions == [".png"]
    click(window, find(window, "moveToTrashButton"))
    pump(300)
    click(window, find(window, "confirmMoveButton"))
    qtbot.waitUntil(lambda: controller.page == "done", timeout=20_000)
    assert desktop.trashed == [png_copy]
    assert Path(mixed_copy).is_file()
    assert warnings == []


def test_free_up_space_falls_back_to_open_trash_when_locations_are_unknown(
    qtbot, make_ui, demo, desktop
):
    root, _ = demo
    desktop.report_location = False  # e.g. send2trash, which does not say where files went
    controller, window, warnings = make_ui(root)
    _scan(qtbot, window, controller)
    controller.applyRule("newest")
    controller.removeMarked()
    qtbot.waitUntil(lambda: controller.page == "done", timeout=20_000)
    pump(300)
    assert not controller.canFreeUpSpace
    assert find(window, "freeUpSpaceButton") is None
    assert find(window, "openTrashButton") is not None
    assert find(window, "doneTrashHint") is not None
    assert warnings == []


def test_compare_view_shows_fingerprint_and_only_real_previews(qtbot, make_ui, demo, desktop):
    root, paths = demo
    controller, window, warnings = make_ui(root)
    _scan(qtbot, window, controller)
    click(window, find(window, "viewMode_compare"))

    photo = _group_for(controller, paths["photo_old"])
    controller.selectGroup(photo.index)
    pump(300)
    digest = photo.digest.split("#", 1)[0]
    short = find(window, "fingerprintShort").property("text")
    assert short.startswith(digest[:8]) and short.endswith(digest[-6:])
    assert len(find_all(window, "comparePreview")) == 3
    click(window, find(window, "copyFingerprintButton"))
    from PySide6.QtGui import QGuiApplication

    assert QGuiApplication.clipboard().text() == digest

    notes = _group_for(controller, paths["notes"])
    controller.selectGroup(notes.index)
    pump(300)
    areas = find_all(window, "textPreviewArea")
    assert len(areas) == 3  # both copies side by side, plus the preview pane
    assert areas[0].property("text").startswith("# Shopping")

    blob = _group_for(controller, paths["blob"])
    controller.selectGroup(blob.index)
    pump(300)
    assert find_all(window, "comparePreview") == []  # no broken box, just no preview
    assert find(window, "panePreview") is None
    assert warnings == []


def test_links_open_in_the_browser(qtbot, make_ui, demo, desktop):
    root, _ = demo
    controller, window, warnings = make_ui(root)
    click(window, find(window, "donateButton"))
    click(window, find(window, "repoButton"))
    assert find(window, "authorLink", visible_only=False) is None  # only in About now
    assert desktop.urls == [
        "https://www.paypal.com/paypalme/KarimZouine972",
        "https://github.com/karimz1/dupster",
    ]
    click(window, find(window, "settingsButton"))
    pump(300)
    assert find(window, "aboutVersion").property("text") == f"Version {controller.appVersion}"
    from dupster import __version__

    assert controller.appVersion == __version__
    assert __version__ in find(window, "headerVersion").property("text")
    click(window, find(window, "aboutRepoButton"))
    click(window, find(window, "aboutDonateButton"))
    assert desktop.urls[-2:] == [
        "https://github.com/karimz1/dupster",
        "https://www.paypal.com/paypalme/KarimZouine972",
    ]
    author = find(window, "aboutAuthorLink")
    assert "independent project" in author.property("text")
    author.linkActivated.emit("author")
    assert desktop.urls[-1] == "https://www.karimzouine.com/"
    assert warnings == []


def _fake_releases(
    binary: bytes, name: str, *, other_assets=(), download: bytes | None = None, notes=""
):
    payload = [
        {
            "tag_name": "v9.9.9",
            "prerelease": False,
            "draft": False,
            "html_url": "https://github.com/karimz1/dupster/releases/tag/v9.9.9",
            "body": notes,
            "assets": [
                {"name": n, "browser_download_url": f"https://dl/{n}"}
                for n in (name, up.CHECKSUMS_ASSET, *other_assets)
            ],
        },
        {"tag_name": "v10.0.0-rc.1", "prerelease": True, "draft": False, "assets": []},
    ]
    sums = f"{hashlib.sha256(binary).hexdigest()}  {name}\n".encode()
    routes = {
        up.RELEASES_API: json.dumps(payload).encode(),
        f"https://dl/{name}": binary if download is None else download,
        f"https://dl/{up.CHECKSUMS_ASSET}": sums,
    }
    return lambda url: routes[url]


@pytest.mark.parametrize("package", [None, "installed"], ids=["pip", "unregistered-folder"])
def test_update_banner_opens_the_release_page(qtbot, make_ui, demo, desktop, package):
    root, _ = demo
    fetch = _fake_releases(
        b"bin", "dupster-setup-windows-amd64.exe", other_assets=("dupster-gui-windows-amd64.exe",)
    )
    requests = []

    def record(url):
        requests.append(url)
        return fetch(url)

    controller, window, warnings = make_ui(root, fetch=record)
    env = {up.PACKAGE_ENV: package} if package else {}
    controller.updater.kind = up.install_kind(frozen=bool(package), env=env)
    if package:
        controller.updater.platform = "win32"
    assert find(window, "updateBanner") is None

    controller.updater.check(False)
    qtbot.waitUntil(lambda: controller.updater.state == "available", timeout=20_000)
    pump(200)
    assert find(window, "updateBanner") is not None
    assert find(window, "updateBannerText").property("text") == "Update available: Dupster 9.9.9"
    install = find(window, "updateInstallButton")
    assert install.property("text") == "Get the update"
    click(window, install)
    assert desktop.urls == ["https://github.com/karimz1/dupster/releases/tag/v9.9.9"]
    assert requests == [up.RELEASES_API]

    click(window, find(window, "updateDismissButton"))
    pump(200)
    assert find(window, "updateBanner") is None
    assert warnings == []


@pytest.mark.parametrize("valid_setup", [True, False], ids=["verified", "tampered"])
def test_windows_update_downloads_and_launches_nsis_setup(
    make_ui, tmp_path, desktop, monkeypatch, valid_setup
):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    name = "dupster-setup-windows-amd64.exe"
    fetch = _fake_releases(
        b"NEW SETUP",
        name,
        other_assets=("dupster-gui-windows-amd64.exe",),
        download=None if valid_setup else b"TAMPERED",
        notes="## Improvements\n\n**Faster previews.**\n\n<!-- dupster-downloads -->\nDownload links",
    )
    controller, window, warnings = make_ui(fetch=fetch)
    updater = controller.updater
    updater.kind = up.InstallKind.GUI_INSTALLER
    updater.platform = "win32"
    monkeypatch.setattr(up.platform, "machine", lambda: "AMD64")
    target = tmp_path / name
    updater.target = str(target)
    launched = []
    updater.run_installer = launched.append

    updater.check(True)
    wait_for(lambda: updater.state == "available")
    click(window, find(window, "updateNotesButton"))
    notes = find(window, "updateNotesText")
    assert notes.property("text") == "Improvements\nFaster previews."
    QTest.keyClick(window, Qt.Key.Key_Escape)
    wait_for(lambda: find(window, "updateNotesText") is None)
    install = find(window, "updateInstallButton")
    assert install.property("text") == "Update now"
    click(window, install)
    if valid_setup:
        wait_for(lambda: updater.state == "installed")
        assert target.read_bytes() == b"NEW SETUP"
        assert launched == [str(target)]
        assert desktop.urls == []
    else:
        wait_for(lambda: desktop.urls)
        assert updater.state == "available"
        assert not target.exists()
        assert launched == []
        assert "could not be installed" in find(window, "toastMessage").property("text")
    assert warnings == []


@pytest.mark.parametrize(
    "kind,system,machine,name",
    [
        (up.InstallKind.STANDALONE, "linux", "x86_64", "dupster-linux-amd64"),
        (up.InstallKind.GUI_PORTABLE, "win32", "AMD64", "dupster-gui-windows-amd64.exe"),
        (up.InstallKind.GUI_PORTABLE, "win32", "ARM64", "dupster-gui-windows-arm64.exe"),
    ],
)
def test_self_updater_uses_the_matching_asset(
    qtbot, make_ui, demo, tmp_path, desktop, monkeypatch, kind, system, machine, name
):
    root, _ = demo
    fetch = _fake_releases(
        b"NEW BINARY",
        name,
        other_assets=("dupster-setup-windows-amd64.exe", "dupster-windows-amd64.exe"),
    )
    controller, window, warnings = make_ui(root, fetch=fetch)
    updater = controller.updater
    target = tmp_path / name
    target.write_bytes(b"OLD")
    restarted = []
    updater.kind, updater.platform, updater.target = kind, system, str(target)
    updater.restart = restarted.append
    monkeypatch.setattr(up.platform, "machine", lambda: machine)
    updater.check(False)
    qtbot.waitUntil(lambda: updater.state == "available", timeout=20_000)
    assert find(window, "updateInstallButton").property("text") == "Update now"
    click(window, find(window, "updateInstallButton"))
    qtbot.waitUntil(lambda: updater.state == "installed", timeout=20_000)
    assert target.read_bytes() == b"NEW BINARY"
    assert restarted == [str(target)]
    if system == "win32":
        assert target.with_suffix(".exe.old").read_bytes() == b"OLD"
    assert desktop.urls == [] and warnings == []


def test_portable_checksum_failure_keeps_the_app(
    qtbot, make_ui, demo, tmp_path, desktop, monkeypatch
):
    root, _ = demo
    name = "dupster-gui-windows-amd64.exe"
    controller, window, _ = make_ui(
        root, fetch=_fake_releases(b"NEW BINARY", name, download=b"invalid download")
    )
    target = tmp_path / name
    target.write_bytes(b"OLD")
    updater = controller.updater
    updater.kind, updater.platform, updater.target = (
        up.InstallKind.GUI_PORTABLE,
        "win32",
        str(target),
    )
    monkeypatch.setattr(up.platform, "machine", lambda: "AMD64")
    restarted = []
    updater.restart = restarted.append

    updater.check(False)
    qtbot.waitUntil(lambda: updater.state == "available", timeout=20_000)
    click(window, find(window, "updateInstallButton"))
    qtbot.waitUntil(lambda: bool(desktop.urls), timeout=20_000)
    assert desktop.urls == ["https://github.com/karimz1/dupster/releases/tag/v9.9.9"]
    assert updater.state == "available"
    assert target.read_bytes() == b"OLD"
    assert not restarted


@pytest.mark.parametrize(
    "result,started", [(True, True), (False, False), ((True, 42), True), ((False, 0), False)]
)
def test_update_restart_resets_frozen_environment(monkeypatch, result, started):
    from unittest.mock import Mock

    from dupster.ui.gui import updater

    process = Mock()
    process.startDetached.return_value = result
    process.errorString.return_value = "launch failed"
    app = Mock()
    monkeypatch.setattr(updater, "QProcess", lambda: process)
    monkeypatch.setattr(updater, "QCoreApplication", app)

    if started:
        updater.restart_into("Dupster.exe")
        app.quit.assert_called_once_with()
    else:
        with pytest.raises(up.UpdateError, match="launch failed"):
            updater.restart_into("Dupster.exe")
        app.quit.assert_not_called()
    process.setProgram.assert_called_once_with("Dupster.exe")
    process.setArguments.assert_called_once_with(["gui"])
    environment = process.setProcessEnvironment.call_args.args[0]
    assert environment.value("PYINSTALLER_RESET_ENVIRONMENT") == "1"


@pytest.mark.parametrize("scope", [False, True])
def test_nsis_launcher_passes_scope_and_running_app_pid(monkeypatch, scope):
    from unittest.mock import Mock

    from dupster.ui.gui import updater

    monkeypatch.setattr(up, "windows_install_scope", lambda executable: scope)
    launch = Mock()
    monkeypatch.setattr(updater, "_launch_and_quit", launch)
    updater.launch_installer("setup.exe")
    args = [f"/UPDATE={os.getpid()}"]
    if scope:
        args.append("/ALLUSERS")
    launch.assert_called_once_with("setup.exe", args)


def test_update_check_failure_shows_details_only_for_manual_checks(make_ui, settings, desktop):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    controller, window, warnings = make_ui()  # fetch raises OSError("offline")
    toasts = []
    controller.toast.connect(lambda m, t: toasts.append(m))
    controller.updater.check(False)
    wait_for(lambda: controller.updater.state == "idle")
    assert toasts == [] and find(window, "updateBanner") is None
    assert controller.updater.checkError == ""

    click(window, find(window, "settingsButton"))
    wait_for(lambda: find(window, "settingsDialog").property("opened"))
    assert find(window, "updateErrorDetails") is None
    assert controller.updater.enabled
    click(window, find(window, "autoUpdateCheck"))
    assert not controller.updater.enabled
    assert settings.value("updates/check") in (False, "false")

    click(window, find(window, "checkUpdatesButton"))
    wait_for(lambda: controller.updater.state == "check_failed")
    assert find(window, "errorDetailsText") is None
    assert toasts == [] and find(window, "updateBanner") is None
    click(window, find(window, "updateErrorDetails"))
    assert find(window, "errorDetailsText").property("text") == "offline"
    click(window, find(window, "errorIssuesButton"))
    assert desktop.urls == ["https://github.com/karimz1/dupster/issues"]
    QTest.keyClick(window, Qt.Key.Key_Escape)
    wait_for(lambda: find(window, "errorDetailsText") is None)

    controller.updater.fetch = lambda _url: b"[]"
    click(window, find(window, "checkUpdatesButton"))
    wait_for(lambda: controller.updater.state == "current")
    assert find(window, "updateErrorDetails") is None
    assert warnings == []


def test_unexpected_error_offers_the_same_details_dialog(make_ui, desktop):
    controller, window, warnings = make_ui()
    controller.errorDetails.emit("", "RuntimeError: unexpected test failure")
    pump()
    assert find(window, "toastMessage").property("text") == "An unexpected error occurred."
    assert find(window, "errorDetailsText") is None
    click(window, find(window, "toastErrorDetails"))
    assert find(window, "errorDetailsText").property("text") == (
        "RuntimeError: unexpected test failure"
    )
    click(window, find(window, "errorIssuesButton"))
    assert desktop.urls == ["https://github.com/karimz1/dupster/issues"]
    assert warnings == []


def test_trash_is_called_recycle_bin_on_windows(qapp, settings, monkeypatch):
    import sys

    from dupster.ui.gui.controller import Controller

    monkeypatch.setattr(sys, "platform", "win32")
    assert Controller(settings=settings).trashName == "Recycle Bin"
    monkeypatch.setattr(sys, "platform", "darwin")
    assert Controller(settings=settings).trashName == "Trash"
