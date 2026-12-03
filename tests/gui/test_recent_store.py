import os
import sqlite3

from dupster.ui.gui.recent_store import RecentStore


def _dirs(tmp_path, *names):
    out = []
    for n in names:
        d = tmp_path / n
        d.mkdir()
        out.append(str(d))
    return out


def test_add_orders_by_last_use_and_dedupes(tmp_path):
    a, b = _dirs(tmp_path, "a", "b")
    store = RecentStore(str(tmp_path / "db" / "recent.sqlite3"))
    store.add(a, when=1)
    store.add(b, when=2)
    store.add(a + os.sep, when=3)  # same folder, trailing slash
    entries = store.entries()
    assert [e.path for e in entries] == [a, b]
    assert entries[0].use_count == 2 and entries[0].last_used == 3


def test_limit_keeps_the_newest(tmp_path):
    store = RecentStore(str(tmp_path / "recent.sqlite3"), limit=3)
    for i in range(6):
        store.add(str(tmp_path / f"f{i}"), when=i)
    assert [os.path.basename(e.path) for e in store.entries()] == ["f5", "f4", "f3"]


def test_remove_clear_and_undo(tmp_path):
    a, b, c = _dirs(tmp_path, "a", "b", "c")
    store = RecentStore(str(tmp_path / "recent.sqlite3"))
    for i, p in enumerate((a, b, c)):
        store.add(p, when=i)
    store.remove(b)
    assert [e.path for e in store.entries()] == [c, a]
    removed = store.clear()
    assert store.entries() == []
    store.restore(removed)
    assert [e.path for e in store.entries()] == [c, a]


def test_persists_across_instances_and_reports_missing_folders(tmp_path):
    (a,) = _dirs(tmp_path, "a")
    db = str(tmp_path / "recent.sqlite3")
    RecentStore(db).add(a)
    RecentStore(db).add(str(tmp_path / "gone"))
    entries = {e.path: e.exists for e in RecentStore(db).entries()}
    assert entries == {a: True, str(tmp_path / "gone"): False}


def test_corrupt_database_is_moved_aside_and_recreated(tmp_path):
    db = tmp_path / "recent.sqlite3"
    db.write_bytes(b"this is not a database" * 100)
    store = RecentStore(str(db))
    assert store.recovered_from and os.path.exists(store.recovered_from)
    store.add(str(tmp_path), when=1)
    assert [e.path for e in store.entries()] == [str(tmp_path)]
    with sqlite3.connect(str(db)) as conn:
        assert conn.execute("SELECT count(*) FROM recent_folders").fetchone() == (1,)


def test_import_from_the_old_settings_list(tmp_path):
    store = RecentStore(str(tmp_path / "recent.sqlite3"))
    store.import_paths([str(tmp_path / "newest"), str(tmp_path / "older")])
    assert [os.path.basename(e.path) for e in store.entries()] == ["newest", "older"]
