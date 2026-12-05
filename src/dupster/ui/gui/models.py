"""Duplicate groups as a Qt list model, with filtering, sorting and marks."""

import os
from dataclasses import dataclass, field
from datetime import datetime

from PySide6.QtCore import Property, QAbstractListModel, QByteArray, QModelIndex, Qt, QUrl, Signal

from dupster.domain.filetypes import FileKind, file_kind
from dupster.ui.gui.previews import preview_kind, thumb_url


@dataclass
class GuiFile:
    path: str
    size: int
    mtime: float

    @property
    def name(self) -> str:
        return os.path.basename(self.path)

    @property
    def folder(self) -> str:
        return os.path.dirname(self.path)

    @property
    def preview(self) -> str:
        """ "image", "text" or "" (no preview possible)."""
        cached = self.__dict__.get("_preview")
        if cached is None:
            cached = self.__dict__["_preview"] = preview_kind(self.path)
        return cached


@dataclass
class GuiGroup:
    index: int
    digest: str
    size: int
    files: list = field(default_factory=list)
    ignored: bool = False
    collapsed: bool = False

    @property
    def title(self) -> str:
        """The name most copies share; ties go to the shortest, i.e. the least "(1)"-ish."""
        if not self.files:
            return ""
        names = [f.name for f in self.files]
        return min(set(names), key=lambda n: (-names.count(n), len(n), n))

    @property
    def kind(self) -> FileKind:
        return file_kind(self.files[0].path) if self.files else FileKind.OTHER

    @property
    def image_file(self):
        return next((f for f in self.files if f.preview == "image"), None)

    @property
    def reclaimable(self) -> int:
        return self.size * max(len(self.files) - 1, 0)


def format_date(ts: float) -> str:
    """Fallback date format; the controller swaps in a localised one."""
    if not ts:
        return "—"
    return datetime.fromtimestamp(ts).strftime("%b %d, %Y · %H:%M")


def file_url(path: str) -> str:
    return QUrl.fromLocalFile(path).toString()


def _extension(path: str) -> str:
    return os.path.splitext(path)[1].lower()


ROLE_NAMES = [
    "groupIndex",
    "title",
    "kind",
    "size",
    "count",
    "reclaimable",
    "markedCount",
    "markedBytes",
    "files",
    "thumbUrl",
    "isImage",
    "folderHint",
    "ignored",
    "collapsed",
]
ROLES = {name: Qt.ItemDataRole.UserRole + 1 + i for i, name in enumerate(ROLE_NAMES)}

SORTS = ("size", "count", "name")


class GroupModel(QAbstractListModel):
    """Visible duplicate groups. Marks live in a shared set owned by the controller."""

    extensionsChanged = Signal()
    collapsedChanged = Signal()

    def __init__(self, marked: set, parent=None):
        super().__init__(parent)
        self._marked = marked
        self.date_fn = format_date
        self._groups: list[GuiGroup] = []
        self._visible: list[GuiGroup] = []
        self._extensions: list[str] = []
        self._text = ""
        self._kind = "all"
        # None allows every extension. An empty set allows none.
        self._filter_extensions: frozenset[str] | None = None
        self._sort = "size"

    # -- Qt model API -----------------------------------------------------
    def roleNames(self):  # noqa: N802
        return {role: QByteArray(name.encode()) for name, role in ROLES.items()}

    def rowCount(self, parent=QModelIndex()):  # noqa: N802
        return 0 if parent.isValid() else len(self._visible)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self._visible):
            return None
        return self.group_value(self._visible[index.row()], role)

    def group_value(self, g: GuiGroup, role: int):
        if role == ROLES["groupIndex"]:
            return g.index
        if role in (ROLES["title"], Qt.ItemDataRole.DisplayRole):
            return g.title
        if role == ROLES["kind"]:
            return g.kind.value
        if role == ROLES["size"]:
            return float(g.size)
        if role == ROLES["count"]:
            return len(g.files)
        if role == ROLES["reclaimable"]:
            return float(g.reclaimable)
        if role == ROLES["markedCount"]:
            return sum(1 for f in g.files if self.is_marked(f.path))
        if role == ROLES["markedBytes"]:
            return float(sum(g.size for f in g.files if self.is_marked(f.path)))
        if role == ROLES["files"]:
            return self.file_dicts(g)
        if role == ROLES["thumbUrl"]:
            f = g.image_file
            return thumb_url(f.path) if f else ""
        if role == ROLES["isImage"]:
            return g.image_file is not None
        if role == ROLES["folderHint"]:
            folders = sorted({os.path.basename(f.folder) or f.folder for f in g.files})
            return ", ".join(folders[:3]) + (" …" if len(folders) > 3 else "")
        if role == ROLES["ignored"]:
            return g.ignored
        if role == ROLES["collapsed"]:
            return g.collapsed
        return None

    def file_dicts(self, g: GuiGroup) -> list:
        newest = max(f.mtime for f in g.files) if g.files else 0
        oldest = min(f.mtime for f in g.files) if g.files else 0
        return [
            {
                "path": f.path,
                "name": f.name,
                "folder": f.folder,
                "url": thumb_url(f.path) if f.preview == "image" else "",
                "fileUrl": file_url(f.path),
                "previewKind": f.preview,
                "size": float(f.size),
                "modified": self.date_fn(f.mtime),
                "marked": self.is_marked(f.path),
                "canMark": not g.ignored and self.can_mark(f.path),
                "isImage": f.preview == "image",
                "kind": g.kind.value,
                "isNewest": len(g.files) > 1 and f.mtime == newest and newest != oldest,
                "isOldest": len(g.files) > 1 and f.mtime == oldest and newest != oldest,
            }
            for f in g.files
        ]

    # -- content ------------------------------------------------------------
    @property
    def groups(self) -> list:
        return self._groups

    @property
    def visible(self) -> list:
        return self._visible

    @Property("QStringList", notify=extensionsChanged)
    def extensions(self) -> list[str]:
        return self._extensions

    @Property(bool, notify=collapsedChanged)
    def allVisibleCollapsed(self) -> bool:  # noqa: N802
        return bool(self._visible) and all(group.collapsed for group in self._visible)

    def set_group_collapsed(self, group: GuiGroup, collapsed: bool) -> None:
        if group.collapsed != collapsed:
            group.collapsed = collapsed
            self.refresh_group(group.index, ("collapsed",))
            self.collapsedChanged.emit()

    def toggle_visible_collapsed(self) -> None:
        if not self._visible:
            return
        collapsed = not self.allVisibleCollapsed
        for group in self._visible:
            group.collapsed = collapsed
        self.refresh_all(("collapsed",))
        self.collapsedChanged.emit()

    def set_groups(self, groups: list) -> None:
        self._groups = list(groups)
        self._rebuild()
        extensions = sorted({_extension(f.path) for g in self._groups for f in g.files})
        if extensions != self._extensions:
            self._extensions = extensions
            self.extensionsChanged.emit()

    def set_filter(self, text: str, kind: str, extensions: frozenset[str] | None = None) -> None:
        self._text = text.strip().lower()
        self._kind = kind or "all"
        self._filter_extensions = extensions
        self._rebuild()

    def can_mark(self, path: str) -> bool:
        return self._filter_extensions is None or _extension(path) in self._filter_extensions

    def is_marked(self, path: str) -> bool:
        return path in self._marked and self.can_mark(path)

    def set_sort(self, sort: str) -> None:
        self._sort = sort if sort in SORTS else "size"
        self._rebuild()

    def _accepts(self, g: GuiGroup) -> bool:
        if self._filter_extensions is not None:
            if not any(self.can_mark(f.path) for f in g.files):
                return False
        elif self._kind != "all" and g.kind.value != self._kind:
            return False
        if self._text and not any(self._text in f.path.lower() for f in g.files):
            return False
        return True

    def _rebuild(self) -> None:
        self.beginResetModel()
        rows = [g for g in self._groups if self._accepts(g)]
        if self._sort == "count":
            rows.sort(key=lambda g: (-len(g.files), -g.reclaimable, g.index))
        elif self._sort == "name":
            rows.sort(key=lambda g: (g.title.lower(), g.index))
        else:
            rows.sort(key=lambda g: (-g.reclaimable, g.index))
        self._visible = rows
        self.endResetModel()
        self.collapsedChanged.emit()

    def refresh_group(self, group_index: int, roles: tuple = ()) -> None:
        for row, g in enumerate(self._visible):
            if g.index == group_index:
                idx = self.index(row, 0)
                self.dataChanged.emit(idx, idx, [ROLES[role] for role in roles])
                return

    def refresh_all(self, roles: tuple = ()) -> None:
        if self._visible:
            self.dataChanged.emit(
                self.index(0, 0),
                self.index(len(self._visible) - 1, 0),
                [ROLES[role] for role in roles],
            )

    def drop_paths(self, removed: set) -> None:
        """Forget removed files; groups left with a single file are no longer duplicates."""
        kept = []
        for g in self._groups:
            g.files = [f for f in g.files if f.path not in removed]
            if len(g.files) > 1:
                kept.append(g)
        self.set_groups(kept)

    def kind_counts(self) -> dict:
        counts = {"all": len(self._groups)}
        for g in self._groups:
            counts[g.kind.value] = counts.get(g.kind.value, 0) + 1
        return counts
