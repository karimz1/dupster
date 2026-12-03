import pytest

from dupster.application.selection import FileInfo, KeepRule, choose_keeper, marks_for_rule

FILES = [
    FileInfo("/b/deep/folder/IMG_1.jpg", 10, mtime=300.0),
    FileInfo("/a/IMG_1.jpg", 10, mtime=100.0),
    FileInfo("/c/IMG_1 copy.jpg", 10, mtime=200.0),
]


@pytest.mark.parametrize(
    ("rule", "expected"),
    [
        (KeepRule.NEWEST, "/b/deep/folder/IMG_1.jpg"),
        (KeepRule.OLDEST, "/a/IMG_1.jpg"),
        (KeepRule.SHORTEST_PATH, "/a/IMG_1.jpg"),
        ("newest", "/b/deep/folder/IMG_1.jpg"),
    ],
)
def test_choose_keeper(rule, expected):
    assert choose_keeper(FILES, rule) == expected


def test_ties_break_on_path():
    files = [FileInfo("/z", 1, 5.0), FileInfo("/y", 1, 5.0)]
    assert choose_keeper(files, KeepRule.NEWEST) == "/y"
    assert choose_keeper(files, KeepRule.OLDEST) == "/y"


def test_marks_always_leave_one_per_group():
    other = [FileInfo("/x1", 1, 1.0), FileInfo("/x2", 1, 2.0)]
    marked = marks_for_rule([FILES, other, [FileInfo("/solo", 1, 1.0)]], KeepRule.OLDEST)
    assert marked == {"/b/deep/folder/IMG_1.jpg", "/c/IMG_1 copy.jpg", "/x2"}


def test_empty_group_is_an_error():
    with pytest.raises(ValueError):
        choose_keeper([], KeepRule.NEWEST)


def test_from_path_reads_mtime(tmp_path):
    p = tmp_path / "f.txt"
    p.write_text("hi")
    info = FileInfo.from_path(str(p))
    assert info.size == 2 and info.mtime > 0
    missing = FileInfo.from_path(str(tmp_path / "nope"), size=7)
    assert missing.size == 7 and missing.mtime == 0.0
