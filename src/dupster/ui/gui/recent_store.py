"""Recently scanned folders, kept in a small SQLite database.

The file lives in the per-user app data folder. A damaged database is moved
aside and replaced with an empty one, so a broken file never stops the app.
"""

import os
import sqlite3
import threading
import time
from dataclasses import dataclass
from typing import Optional

DEFAULT_LIMIT = 20
SCHEMA = """
CREATE TABLE IF NOT EXISTS recent_folders (
    path TEXT PRIMARY KEY,
    last_used REAL NOT NULL,
    use_count INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX IF NOT EXISTS recent_by_time ON recent_folders(last_used DESC);
CREATE TABLE IF NOT EXISTS removal_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    time REAL NOT NULL,
    action TEXT NOT NULL,
    path TEXT NOT NULL,
    size INTEGER NOT NULL DEFAULT 0,
    kept TEXT NOT NULL DEFAULT '',
    sha256 TEXT NOT NULL DEFAULT ''
);
"""
HISTORY_LIMIT = 5000


@dataclass(frozen=True)
class RecentFolder:
    path: str
    last_used: float
    use_count: int = 1

    @property
    def exists(self) -> bool:
        return os.path.isdir(self.path)


def _normalise(path: str) -> str:
    return os.path.abspath(os.path.expanduser(path))


class RecentStore:
    def __init__(self, db_path: str, limit: int = DEFAULT_LIMIT):
        self.db_path = db_path
        self.limit = max(1, int(limit))
        self._lock = threading.Lock()
        self._conn: Optional[sqlite3.Connection] = None
        self.recovered_from: Optional[str] = None  # where a damaged file was moved
        self._open()

    # ------------------------------------------------------------- plumbing
    def _connect(self) -> sqlite3.Connection:
        folder = os.path.dirname(self.db_path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        conn = sqlite3.connect(self.db_path, timeout=2.0, check_same_thread=False)
        try:
            conn.executescript(SCHEMA)
            conn.execute("SELECT count(*) FROM recent_folders").fetchone()
        except sqlite3.Error:
            conn.close()  # Windows keeps the file locked while it is open
            raise
        return conn

    def _open(self) -> None:
        try:
            self._conn = self._connect()
        except sqlite3.DatabaseError:
            self._recover()

    def _recover(self) -> None:
        """Move a damaged database aside and start fresh."""
        if self._conn is not None:
            try:
                self._conn.close()
            except sqlite3.Error:
                pass
            self._conn = None
        if os.path.exists(self.db_path):
            aside = f"{self.db_path}.corrupt-{int(time.time())}"
            try:
                os.replace(self.db_path, aside)
                self.recovered_from = aside
            except OSError:
                try:
                    os.remove(self.db_path)
                except OSError:
                    pass
        try:
            self._conn = self._connect()
        except (sqlite3.Error, OSError):
            # Still unusable (locked, read-only disk): keep the list for this session only.
            self._conn = sqlite3.connect(":memory:", check_same_thread=False)
            self._conn.executescript(SCHEMA)

    def _run(self, sql: str, args: tuple = (), many: bool = False):
        with self._lock:
            for attempt in range(2):
                try:
                    with self._conn:  # type: ignore[union-attr]
                        cur = (self._conn.executemany if many else self._conn.execute)(sql, args)  # type: ignore[union-attr]
                        return cur.fetchall()
                except sqlite3.DatabaseError:
                    if attempt:
                        raise
                    self._recover()
        return []

    def close(self) -> None:
        with self._lock:
            if self._conn is not None:
                self._conn.close()
                self._conn = None

    # ------------------------------------------------------------------ API
    def add(self, path: str, when: Optional[float] = None) -> None:
        when = time.time() if when is None else when
        self._run(
            "INSERT INTO recent_folders(path, last_used, use_count) VALUES (?, ?, 1) "
            "ON CONFLICT(path) DO UPDATE SET last_used = excluded.last_used, "
            "use_count = use_count + 1",
            (_normalise(path), when),
        )
        self._trim()

    def _trim(self) -> None:
        self._run(
            "DELETE FROM recent_folders WHERE path NOT IN "
            "(SELECT path FROM recent_folders ORDER BY last_used DESC LIMIT ?)",
            (self.limit,),
        )

    def entries(self) -> list:
        rows = self._run(
            "SELECT path, last_used, use_count FROM recent_folders ORDER BY last_used DESC LIMIT ?",
            (self.limit,),
        )
        return [RecentFolder(*row) for row in rows]

    def remove(self, path: str) -> None:
        self._run("DELETE FROM recent_folders WHERE path = ?", (_normalise(path),))

    def clear(self) -> list:
        """Forget every folder and return them, so the UI can offer Undo."""
        removed = self.entries()
        self._run("DELETE FROM recent_folders")
        return removed

    def restore(self, entries: list) -> None:
        self._run(
            "INSERT OR REPLACE INTO recent_folders(path, last_used, use_count) VALUES (?, ?, ?)",
            [(e.path, e.last_used, e.use_count) for e in entries],
            many=True,
        )
        self._trim()

    def import_paths(self, paths: list) -> None:
        """One-time import of the older QSettings list (newest first)."""
        now = time.time()
        for i, path in enumerate(reversed(list(paths))):
            self.add(str(path), when=now - len(paths) + i)

    # -------------------------------------------------------- removal log
    def log_removals(self, rows: list) -> None:
        """Append (time, action, path, size, kept, sha256) rows; keeps the newest few thousand."""
        if not rows:
            return
        self._run(
            "INSERT INTO removal_log(time, action, path, size, kept, sha256) VALUES (?, ?, ?, ?, ?, ?)",
            [tuple(r) for r in rows],
            many=True,
        )
        self._run(
            "DELETE FROM removal_log WHERE id NOT IN "
            "(SELECT id FROM removal_log ORDER BY id DESC LIMIT ?)",
            (HISTORY_LIMIT,),
        )

    def removal_history(self, limit: int = 200) -> list:
        return self._run(
            "SELECT time, action, path, size, kept, sha256 FROM removal_log ORDER BY id DESC LIMIT ?",
            (int(limit),),
        )
