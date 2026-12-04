import os
from pathlib import Path

import pytest

from dupster.application.cleanup import (
    PlanItem,
    RemovalMode,
    TrashUnavailableError,
    UnsafePlanError,
    execute_plan,
    plan_from_dicts,
    plan_from_marks,
)


def write(p: Path, data: bytes = b"x" * 1000) -> str:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return str(p)


class FakeTrash:
    def __init__(self, trash_dir: Path):
        self.dir = trash_dir
        self.dir.mkdir()
        self.calls: list[str] = []

    def __call__(self, path: str) -> None:
        self.calls.append(path)
        os.replace(path, self.dir / f"{len(self.calls)}-{os.path.basename(path)}")


@pytest.fixture()
def group(tmp_path):
    keep = write(tmp_path / "a" / "photo.jpg")
    dup1 = write(tmp_path / "b" / "photo.jpg")
    dup2 = write(tmp_path / "c" / "photo (1).jpg")
    return keep, dup1, dup2


def test_trash_is_the_default_and_keeps_the_keeper(tmp_path, group):
    keep, dup1, dup2 = group
    trash = FakeTrash(tmp_path / "trash")
    report = execute_plan([PlanItem(1, (keep,), (dup1, dup2), 1000)], trash=trash)
    assert report.mode is RemovalMode.TRASH
    assert trash.calls == [dup1, dup2]
    assert report.removed == [dup1, dup2]
    assert report.bytes_reclaimed == 2000
    assert os.path.exists(keep)
    assert not os.path.exists(dup1) and not os.path.exists(dup2)
    assert len(list((tmp_path / "trash").iterdir())) == 2


def test_dry_run_touches_nothing(tmp_path, group):
    keep, dup1, dup2 = group
    trash = FakeTrash(tmp_path / "trash")
    report = execute_plan([PlanItem(1, (keep,), (dup1, dup2))], dry_run=True, trash=trash)
    assert report.dry_run
    assert report.removed == [dup1, dup2]
    assert report.bytes_reclaimed == 2000
    assert trash.calls == []
    assert all(os.path.exists(p) for p in group)


def test_dry_run_needs_no_trash_backend(group, monkeypatch):
    monkeypatch.setattr("dupster.application.cleanup.default_trash", lambda: None)
    keep, dup1, _ = group
    report = execute_plan([PlanItem(1, (keep,), (dup1,))], dry_run=True)
    assert report.removed == [dup1]


def test_missing_trash_backend_refuses_before_touching_anything(group, monkeypatch):
    monkeypatch.setattr("dupster.application.cleanup.default_trash", lambda: None)
    keep, dup1, _ = group
    with pytest.raises(TrashUnavailableError):
        execute_plan([PlanItem(1, (keep,), (dup1,))])
    assert os.path.exists(dup1)


def test_delete_mode_removes_permanently(group):
    keep, dup1, dup2 = group
    report = execute_plan([PlanItem(1, (keep,), (dup1, dup2))], mode=RemovalMode.DELETE)
    assert report.removed_count == 2
    assert os.path.exists(keep) and not os.path.exists(dup1)


def test_refuses_to_remove_every_copy(group):
    _, dup1, dup2 = group
    with pytest.raises(UnsafePlanError, match="keep at least one"):
        execute_plan([PlanItem(1, (), (dup1, dup2))], mode=RemovalMode.DELETE)
    assert os.path.exists(dup1) and os.path.exists(dup2)


def test_refuses_when_keeper_vanished(group):
    keep, dup1, _ = group
    os.remove(keep)
    with pytest.raises(UnsafePlanError, match="none of the files to keep"):
        execute_plan([PlanItem(1, (keep,), (dup1,))], mode=RemovalMode.DELETE)
    assert os.path.exists(dup1)


def test_refuses_keep_and_remove_overlap(group):
    keep, dup1, _ = group
    with pytest.raises(UnsafePlanError, match="both keep and remove"):
        execute_plan([PlanItem(1, (keep,), (keep, dup1))], mode=RemovalMode.DELETE)


def test_refuses_os_protected_paths(group, monkeypatch):
    keep, dup1, _ = group
    monkeypatch.setattr("dupster.application.cleanup.is_os_protected", lambda p: p == dup1)
    with pytest.raises(UnsafePlanError, match="protected"):
        execute_plan([PlanItem(1, (keep,), (dup1,))], mode=RemovalMode.DELETE)
    assert os.path.exists(dup1)


def test_whole_plan_is_validated_before_anything_is_removed(tmp_path, group):
    keep, dup1, dup2 = group
    other = write(tmp_path / "d" / "other.bin", b"y" * 10)
    with pytest.raises(UnsafePlanError):
        execute_plan(
            [PlanItem(1, (keep,), (dup1,)), PlanItem(2, (), (other, dup2))],
            mode=RemovalMode.DELETE,
        )
    assert os.path.exists(dup1)


def test_changed_and_missing_files_are_skipped_not_fatal(group):
    keep, dup1, dup2 = group
    Path(dup1).write_bytes(b"changed")
    os.remove(dup2)
    report = execute_plan([PlanItem(1, (keep,), (dup1, dup2), 1000)], mode=RemovalMode.DELETE)
    assert report.removed == []
    reasons = dict(report.failed)
    assert "changed" in reasons[dup1]
    assert "no longer exists" in reasons[dup2]
    assert os.path.exists(dup1)


@pytest.mark.skipif(not hasattr(os, "symlink"), reason="needs symlinks")
def test_symlinks_are_never_removed(tmp_path, group):
    keep, dup1, _ = group
    link = str(tmp_path / "link.jpg")
    try:
        os.symlink(keep, link)
    except OSError:
        pytest.skip("symlinks not permitted")
    report = execute_plan([PlanItem(1, (dup1,), (link,))], mode=RemovalMode.DELETE)
    assert report.removed == []
    assert os.path.islink(link) and os.path.exists(keep)


def test_trash_errors_are_reported_per_file(group):
    keep, dup1, dup2 = group

    def flaky(path):
        if path == dup1:
            raise OSError("permission denied")
        os.remove(path)

    report = execute_plan([PlanItem(1, (keep,), (dup1, dup2))], trash=flaky)
    assert report.removed == [dup2]
    assert report.failed == [(dup1, "permission denied")]
    assert not report.ok


def test_hardlinks_free_no_space(tmp_path):
    keep = write(tmp_path / "a.bin")
    link = str(tmp_path / "b.bin")
    try:
        os.link(keep, link)
    except OSError:
        pytest.skip("hardlinks not permitted")
    report = execute_plan([PlanItem(1, (keep,), (link,))], mode=RemovalMode.DELETE)
    assert report.removed == [link]
    assert report.bytes_reclaimed == 0
    assert os.path.exists(keep)


def test_progress_is_reported(group):
    keep, dup1, dup2 = group
    ticks = []
    execute_plan(
        [PlanItem(1, (keep,), (dup1, dup2))],
        dry_run=True,
        on_progress=lambda done, total: ticks.append((done, total)),
    )
    assert ticks == [(1, 2), (2, 2)]


def test_plan_from_dicts_and_marks(group):
    keep, dup1, dup2 = group
    items = plan_from_dicts([{"group": 3, "hash": "h", "keep": keep, "delete": [dup1, dup2]}])
    assert items == [PlanItem(3, (keep,), (dup1, dup2))]

    marks = plan_from_marks([(1, [keep, dup1, dup2], 1000), (2, ["x", "y"], 5)], {dup1})
    assert marks == [PlanItem(1, (keep, dup2), (dup1,), 1000)]

    every = plan_from_marks([(1, [keep, dup1], 1000)], {keep, dup1})
    with pytest.raises(UnsafePlanError):
        execute_plan(every, dry_run=True)


# ------------------------------------------------------------ free up space
from dupster.application.cleanup import (  # noqa: E402
    TrashedFile,
    is_trash_location,
    purge_trashed,
    trash_companions,
)


class FreedesktopTrash:
    """Moves files into a freedesktop-style Trash folder and reports where."""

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


def _pair(tmp_path, name, data=b"same content " * 100):
    keep = tmp_path / "keep" / name
    copy = tmp_path / "copy" / name
    for p in (keep, copy):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    return str(keep), str(copy)


def test_trashing_records_where_each_file_went_and_purge_deletes_only_those(tmp_path):
    trash = FreedesktopTrash(tmp_path / "home")
    unrelated = trash.files / "holiday.jpg"
    unrelated.write_bytes(b"not from dupster")
    keep, copy = _pair(tmp_path, "a.txt")
    keep2, copy2 = _pair(tmp_path, "b.txt", b"other " * 50)
    report = execute_plan(
        [
            PlanItem(group=1, keep=(keep,), remove=(copy,)),
            PlanItem(group=2, keep=(keep2,), remove=(copy2,)),
        ],
        trash=trash,
    )
    assert [t.original for t in report.trashed] == [copy, copy2]
    assert all(os.path.exists(t.location) for t in report.trashed)

    purge = purge_trashed(report.trashed)
    assert purge.removed == [copy, copy2]
    assert purge.bytes_freed == len(b"same content " * 100) + len(b"other " * 50)
    assert not any(os.path.exists(t.location) for t in report.trashed)
    assert list(trash.info.iterdir()) == []  # .trashinfo entries removed too
    assert unrelated.exists()  # the rest of the Trash is untouched
    assert os.path.exists(keep) and os.path.exists(keep2)


def test_purge_leaves_restored_replaced_or_changed_files_alone(tmp_path):
    trash = FreedesktopTrash(tmp_path / "home")
    pairs = [_pair(tmp_path / str(i), f"f{i}.txt") for i in range(3)]
    report = execute_plan(
        [PlanItem(group=i, keep=(k,), remove=(c,)) for i, (k, c) in enumerate(pairs)], trash=trash
    )
    restored, replaced, changed = report.trashed
    os.replace(restored.location, restored.original)  # user restored it from the Trash
    os.remove(replaced.location)
    with open(replaced.location, "wb") as fh:  # something else now has that name
        fh.write(b"x" * replaced.size)
    os.utime(replaced.location, ns=(1, 1))
    with open(changed.location, "ab") as fh:
        fh.write(b"edited")

    purge = purge_trashed(report.trashed)
    assert purge.removed == [] and purge.bytes_freed == 0
    assert purge.missing == [restored.original]
    reasons = dict(purge.failed)
    assert restored.original not in reasons
    assert "could not be matched" in reasons[replaced.original]
    assert "changed" in reasons[changed.original]
    assert os.path.exists(restored.original)
    assert os.path.exists(replaced.location) and os.path.exists(changed.location)


def test_purge_accepts_a_file_restored_during_deletion(tmp_path):
    trash = FreedesktopTrash(tmp_path / "home")
    keep, copy = _pair(tmp_path, "a.txt")
    cleanup = execute_plan([PlanItem(group=1, keep=(keep,), remove=(copy,))], trash=trash)

    def restore_before_delete(location):
        os.replace(location, copy)
        os.remove(location)

    purge = purge_trashed(cleanup.trashed, delete=restore_before_delete)
    assert purge.missing == [copy]
    assert purge.failed == [] and purge.removed == [] and purge.bytes_freed == 0
    assert os.path.exists(copy) and os.path.exists(keep)


@pytest.mark.parametrize("after_lock", ["released", "replaced", "still locked"])
def test_purge_retries_a_windows_file_lock_after_rechecking_identity(tmp_path, after_lock):
    trash = FreedesktopTrash(tmp_path / "home")
    keep, copy = _pair(tmp_path, "a.txt")
    cleanup = execute_plan([PlanItem(group=1, keep=(keep,), remove=(copy,))], trash=trash)
    entry = cleanup.trashed[0]
    calls = []

    def delete(location):
        calls.append(location)
        if len(calls) == 1 or after_lock == "still locked":
            if after_lock == "replaced":
                with open(location, "ab") as changed:
                    changed.write(b"edited")
            error = PermissionError("The file is in use.")
            error.winerror = 32
            raise error
        os.remove(location)

    purge = purge_trashed([entry], delete=delete)
    assert os.path.exists(keep)
    if after_lock == "released":
        assert calls.count(entry.location) == 2
        assert purge.removed == [copy] and purge.failed == []
        assert not os.path.exists(entry.location)
    else:
        expected = "changed" if after_lock == "replaced" else "in use"
        assert len(calls) == (1 if after_lock == "replaced" else 2)
        assert expected in dict(purge.failed)[copy]
        assert purge.removed == [] and os.path.exists(entry.location)


def test_purge_refuses_paths_outside_a_trash(tmp_path):
    victim = tmp_path / "Documents" / "important.txt"
    victim.parent.mkdir()
    victim.write_text("keep me")
    st = victim.stat()
    entry = TrashedFile(str(victim), str(victim), st.st_size, st.st_dev, st.st_ino, st.st_mtime_ns)
    purge = purge_trashed([entry])
    assert purge.removed == [] and victim.exists()
    assert "not in the Trash" in purge.failed[0][1]


def test_unknown_trash_location_is_not_recorded(tmp_path):
    keep, copy = _pair(tmp_path, "c.txt")
    report = execute_plan([PlanItem(group=1, keep=(keep,), remove=(copy,))], trash=os.remove)
    assert report.removed == [copy] and report.trashed == []


def test_trash_locations_and_companions_per_os():
    assert is_trash_location("/home/k/.local/share/Trash/files/a.jpg")
    assert is_trash_location("/media/usb/.Trash-1000/files/a.jpg")
    assert is_trash_location("/Users/k/.Trash/a.jpg")
    assert is_trash_location("/Volumes/USB/.Trashes/501/a.jpg")
    assert is_trash_location("C:\\$Recycle.Bin\\S-1-5-21-1\\$RAB12CD.jpg")
    assert not is_trash_location("/home/k/Pictures/a.jpg")
    assert not is_trash_location("/home/k/Trash/a.jpg")
    assert not is_trash_location("/home/k/.local/share/Trash/files")
    assert trash_companions("/h/.local/share/Trash/files/a.jpg") == [
        os.path.join("/h/.local/share/Trash", "info", "a.jpg.trashinfo")
    ]
    win = "C:\\$Recycle.Bin\\S-1\\$RAB12CD.jpg"
    folder = os.path.split(win)[0]
    assert os.path.join(folder, "$IAB12CD.jpg") in trash_companions(win) or os.sep == "/"
