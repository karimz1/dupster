"""Coarse file categories, so people can say "only photos" instead of listing extensions."""

import os
from collections.abc import Iterable
from enum import Enum


class FileKind(str, Enum):
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    DOCUMENT = "document"
    ARCHIVE = "archive"
    OTHER = "other"


_EXTENSIONS: dict[FileKind, frozenset[str]] = {
    FileKind.IMAGE: frozenset(
        ".jpg .jpeg .png .gif .bmp .webp .tif .tiff .heic .heif .avif .svg .ico .raw "
        ".cr2 .cr3 .nef .arw .dng .orf .rw2 .psd".split()
    ),
    FileKind.VIDEO: frozenset(
        ".mp4 .m4v .mov .avi .mkv .webm .wmv .flv .mpg .mpeg .3gp .mts .m2ts".split()
    ),
    FileKind.AUDIO: frozenset(".mp3 .m4a .aac .flac .wav .ogg .opus .wma .aiff .aif .alac".split()),
    FileKind.DOCUMENT: frozenset(
        ".pdf .doc .docx .odt .rtf .txt .md .xls .xlsx .ods .csv .ppt .pptx .odp .pages "
        ".numbers .key .epub".split()
    ),
    FileKind.ARCHIVE: frozenset(".zip .rar .7z .tar .gz .tgz .bz2 .xz .dmg .iso".split()),
}

_BY_EXTENSION: dict[str, FileKind] = {
    ext: kind for kind, exts in _EXTENSIONS.items() for ext in exts
}


def file_kind(path: str) -> FileKind:
    """Category of `path`, judged by its extension only. Never touches the disk."""
    return _BY_EXTENSION.get(os.path.splitext(path)[1].lower(), FileKind.OTHER)


def kind_filter(kinds: Iterable[FileKind]):
    """Return a predicate accepting paths of any of `kinds`, or None for "everything"."""
    wanted = frozenset(FileKind(k) for k in kinds)
    if not wanted or wanted == frozenset(FileKind):
        return None

    def accept(path: str) -> bool:
        return file_kind(path) in wanted

    return accept
