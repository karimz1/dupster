"""Smart selection: decide which copy of each duplicate group to keep.

Every rule keeps exactly one file per group and marks the rest for removal, so
applying a rule can never select a whole group.
"""

import os
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class KeepRule(str, Enum):
    NEWEST = "newest"
    OLDEST = "oldest"
    SHORTEST_PATH = "shortest_path"


@dataclass(frozen=True)
class FileInfo:
    path: str
    size: int
    mtime: float

    @classmethod
    def from_path(cls, path: str, size: Optional[int] = None) -> "FileInfo":
        try:
            st = os.stat(path)
            return cls(path=path, size=st.st_size if size is None else size, mtime=st.st_mtime)
        except OSError:
            return cls(path=path, size=size or 0, mtime=0.0)


def choose_keeper(files: Sequence[FileInfo], rule: KeepRule) -> str:
    """Path of the one file `rule` keeps. Ties break on the path, so results are stable."""
    if not files:
        raise ValueError("cannot choose a keeper from an empty group")
    rule = KeepRule(rule)
    if rule is KeepRule.NEWEST:
        best = min(files, key=lambda f: (-f.mtime, f.path))
    elif rule is KeepRule.OLDEST:
        best = min(files, key=lambda f: (f.mtime, f.path))
    else:
        best = min(files, key=lambda f: (len(f.path), f.path))
    return best.path


def marks_for_rule(groups: Iterable[Sequence[FileInfo]], rule: KeepRule) -> set[str]:
    """Every path `rule` would remove across `groups`."""
    marked: set[str] = set()
    for files in groups:
        if len(files) < 2:
            continue
        keep = choose_keeper(files, rule)
        marked.update(f.path for f in files if f.path != keep)
    return marked
