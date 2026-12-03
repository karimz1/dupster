from dupster.ui.gui.models import GroupModel, GuiFile, GuiGroup


def group(index, *names, size=10):
    return GuiGroup(
        index, f"h{index}", size, [GuiFile(f"/x/{n}", size, i) for i, n in enumerate(names)]
    )


def test_title_prefers_the_common_short_name():
    assert group(1, "a/IMG_1 (1).jpg", "b/IMG_1.jpg", "c/IMG_1.jpg").title == "IMG_1.jpg"
    assert group(2, "copy of x.pdf", "x.pdf").title == "x.pdf"


def test_filter_sort_and_drop(qapp):
    marked = set()
    model = GroupModel(marked)
    model.set_groups(
        [group(1, "a.jpg", "b.jpg", size=5), group(2, "c.pdf", "d.pdf", "e.pdf", size=100)]
    )
    assert [g.index for g in model.visible] == [2, 1]
    model.set_sort("name")
    assert [g.index for g in model.visible] == [1, 2]
    model.set_filter("", "image")
    assert [g.index for g in model.visible] == [1]
    model.set_filter("", "all")
    assert model.kind_counts() == {"all": 2, "image": 1, "document": 1}
    model.drop_paths({"/x/a.jpg"})
    assert [g.index for g in model.groups] == [2]
