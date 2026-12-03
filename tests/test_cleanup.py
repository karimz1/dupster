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
