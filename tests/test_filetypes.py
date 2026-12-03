import asyncio
from pathlib import Path

from dupster.application.scanner import find_duplicates_detailed_async
from dupster.domain.filetypes import FileKind, file_kind, kind_filter


def test_file_kind_by_extension():
    assert file_kind("/a/IMG_001.JPG") is FileKind.IMAGE
    assert file_kind("movie.mkv") is FileKind.VIDEO
    assert file_kind("song.flac") is FileKind.AUDIO
    assert file_kind("tax.pdf") is FileKind.DOCUMENT
    assert file_kind("backup.zip") is FileKind.ARCHIVE
    assert file_kind("Makefile") is FileKind.OTHER


def test_kind_filter():
    assert kind_filter([]) is None
    assert kind_filter(list(FileKind)) is None
    only_images = kind_filter([FileKind.IMAGE, "video"])
    assert only_images("x.png") and only_images("y.mov")
    assert not only_images("z.pdf")


def test_scanner_include_limits_the_scan(tmp_path: Path):
    for name in ("a.jpg", "b.jpg", "a.pdf", "b.pdf"):
        (tmp_path / name).write_bytes(b"same" * 4096 if name.endswith("jpg") else b"doc" * 4096)
    dupes, stats, _ = asyncio.run(
        find_duplicates_detailed_async(str(tmp_path), include=kind_filter([FileKind.IMAGE]))
    )
    groups = [sorted(Path(p).name for p in paths) for paths in dupes.values()]
    assert groups == [["a.jpg", "b.jpg"]]
    assert stats.skipped_by_filter == 2
