"""Removing folders left empty, and putting trashed files back (undo)."""

import os
from pathlib import Path

import pytest

from dupster.application.cleanup import (
    PlanItem,
    RemovalMode,
    empty_folder_candidates,
    execute_plan,
    folder_is_empty,
    purge_trashed,
    remove_empty_folders,
    restore_trashed,
)


class FreedesktopTrash:
    """Moves files and folders into a freedesktop-style Trash and reports where."""

    def __init__(self, root):
        self.files = root / ".local" / "share" / "Trash" / "files"
        self.info = root / ".local" / "share" / "Trash" / "info"
        self.files.mkdir(parents=True)
        self.info.mkdir(parents=True)

    def __call__(self, path):
        import shutil

        name = os.path.basename(path)
        target = self.files / name
        n = 1
        while target.exists():
            n += 1
            target = self.files / f"{name}.{n}"
        shutil.move(path, target)
        (self.info / (target.name + ".trashinfo")).write_text(f"[Trash Info]\nPath={path}\n")
        return str(target)


def write(p: Path, data: bytes = b"same content " * 100) -> str:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return str(p)


@pytest.fixture()
def tree(tmp_path):
    root = tmp_path / "Photos"
    keep = write(root / "keep" / "a.jpg")
    deep = write(root / "Backup" / "2019" / "June" / "a.jpg")
    junk = write(root / "Backup" / "2019" / "June" / ".DS_Store", b"junk")
    write(root / "Backup" / "2019" / "Thumbs.db", b"junk")
    near = write(root / "Busy" / "a (1).jpg")
    write(root / "Busy" / ".hidden-notes", b"keep me")  # a hidden file keeps the folder
    return root, keep, deep, junk, near


def test_folder_is_empty_ignores_only_os_junk(tmp_path):
    folder = tmp_path / "f"
    folder.mkdir()
    assert folder_is_empty(str(folder))
    for name in (".DS_Store", "Thumbs.db", "desktop.ini"):
        (folder / name).write_bytes(b"x")
    assert folder_is_empty(str(folder))
    (folder / ".hidden").write_bytes(b"x")
    assert not folder_is_empty(str(folder))
    (folder / ".hidden").unlink()
    (folder / "sub").mkdir()
    assert not folder_is_empty(str(folder))


def test_candidates_stay_strictly_inside_the_root(tree):
    root, keep, deep, _, _ = tree
    out = empty_folder_candidates([deep, keep], str(root))
    assert str(root) not in out
    assert all(p.startswith(str(root) + os.sep) for p in out)
    assert out.index(os.path.dirname(deep)) < out.index(os.path.dirname(os.path.dirname(deep)))
    assert empty_folder_candidates([deep], str(root / "keep")) == []  # outside the root


def test_trashing_removes_folders_left_empty_up_to_the_root(tmp_path, tree):
    root, keep, deep, _, near = tree
    trash = FreedesktopTrash(tmp_path / "home")
    report = execute_plan([PlanItem(1, (keep,), (deep, near))], trash=trash)
    remove_empty_folders(report.removed, str(root), trash=trash, report=report)
    backup = root / "Backup"
    assert not backup.exists(), "June, 2019 and Backup only held junk after the move"
    assert sorted(report.removed_folders) == sorted(
        [str(backup / "2019" / "June"), str(backup / "2019"), str(backup)]
    )
    assert (root / "Busy").is_dir(), "a hidden file keeps its folder"
    assert root.is_dir() and (root / "keep" / "a.jpg").exists()
    folders = [t.original for t in report.trashed if t.is_dir]
    assert folders == report.removed_folders, "every removed folder can be restored"


def test_protected_folders_are_never_removed(tmp_path, monkeypatch, tree):
    from dupster.application import cleanup

    root, keep, deep, _, _ = tree
    report = execute_plan([PlanItem(1, (keep,), (deep,))], mode=RemovalMode.DELETE)
    monkeypatch.setattr(cleanup, "is_os_protected", lambda p: "2019" in p)
    remove_empty_folders(report.removed, str(root), mode=RemovalMode.DELETE, report=report)
    assert report.removed_folders == []
    assert (root / "Backup" / "2019" / "June").is_dir()


def test_delete_mode_removes_junk_and_folders(tree):
    root, keep, deep, _, _ = tree
    report = execute_plan([PlanItem(1, (keep,), (deep,))], mode=RemovalMode.DELETE)
    remove_empty_folders(report.removed, str(root), mode=RemovalMode.DELETE, report=report)
    assert not (root / "Backup").exists()
    assert len(report.removed_folders) == 3


def test_purge_deletes_the_trashed_empty_folders_too(tmp_path, tree):
    root, keep, deep, _, _ = tree
    trash = FreedesktopTrash(tmp_path / "home")
    report = execute_plan([PlanItem(1, (keep,), (deep,))], trash=trash)
    remove_empty_folders(report.removed, str(root), trash=trash, report=report)
    purge = purge_trashed(report.trashed)
    assert purge.failed == []
    assert sorted(purge.removed_folders) == sorted(report.removed_folders)
    assert list(trash.files.iterdir()) == []
    assert list(trash.info.iterdir()) == []


def test_undo_puts_files_and_folders_back(tmp_path, tree):
    root, keep, deep, junk, near = tree
    trash = FreedesktopTrash(tmp_path / "home")
    report = execute_plan([PlanItem(1, (keep,), (deep, near))], trash=trash)
    remove_empty_folders(report.removed, str(root), trash=trash, report=report)
    undo = restore_trashed(report.trashed)
    assert undo.ok, undo.failed
    assert sorted(undo.restored) == sorted([deep, near])
    assert undo.restored_folders == [
        str(root / "Backup"),
        str(root / "Backup" / "2019"),
        str(root / "Backup" / "2019" / "June"),
    ]
    assert Path(deep).read_bytes() == Path(keep).read_bytes()
    assert Path(near).exists() and Path(junk).exists()
    assert list(trash.files.iterdir()) == []
    assert list(trash.info.iterdir()) == [], "the .trashinfo entries are cleaned up"


def test_undo_skips_name_conflicts_and_files_gone_from_the_trash(tmp_path):
    trash = FreedesktopTrash(tmp_path / "home")
    keep = write(tmp_path / "keep" / "a.txt")
    one = write(tmp_path / "copies" / "one.txt")
    two = write(tmp_path / "copies" / "two.txt")
    report = execute_plan([PlanItem(1, (keep,), (one, two))], trash=trash)
    Path(one).write_text("a new file with the same name")
    gone = next(t for t in report.trashed if t.original == two)
    os.remove(gone.location)
    undo = restore_trashed(report.trashed)
    reasons = dict(undo.failed)
    assert "already there" in reasons[one]
    assert "no longer in the Trash" in reasons[two]
    assert Path(one).read_text() == "a new file with the same name", "never overwritten"
    assert undo.restored == []


def test_tui_can_delete_folders_left_empty(tmp_path):
    from dupster.application.cleanup import PlanItem
    from dupster.ui.tui.app import DupsterApp

    keep = tmp_path / "Pictures" / "a.jpg"
    dup = tmp_path / "Old" / "2019" / "a.jpg"
    for p in (keep, dup):
        p.parent.mkdir(parents=True)
        p.write_bytes(b"same")
    app = DupsterApp(folder=str(tmp_path), remove_empty_folders=True)
    notes = []
    app.notify = lambda message, **_: notes.append(message)
    report = app._remove([PlanItem(group=1, keep=(str(keep),), remove=(str(dup),))])
    assert report.removed == [str(dup)]
    assert not (tmp_path / "Old").exists() and keep.exists() and tmp_path.is_dir()
    assert "Removed 2 empty folder(s)." in notes


def test_cli_has_a_remove_empty_folders_flag():
    import typer

    from dupster.ui.cli import cli

    command = typer.main.get_command(cli)
    flags = [opt for param in command.params for opt in getattr(param, "opts", [])]
    assert "--remove-empty-folders" in flags
