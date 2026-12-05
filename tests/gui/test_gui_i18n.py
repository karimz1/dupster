"""Translations: every string exists in English, German and Chinese, and switching works."""

import importlib.util
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

pytest.importorskip("PySide6.QtQuick")

from .helpers import click, find, pump, wait_for  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
I18N = ROOT / "src" / "dupster" / "ui" / "gui" / "i18n"
LANGS = ["en", "de", "zh_CN"]


def _tool():
    spec = importlib.util.spec_from_file_location("i18n_tool", ROOT / "tools" / "i18n.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _keys(lang):
    tree = ET.parse(I18N / f"dupster_{lang}.ts")
    return {
        (ctx.findtext("name"), msg.findtext("source"), msg.findtext("comment"))
        for ctx in tree.getroot().iter("context")
        for msg in ctx.iter("message")
    }


def test_every_string_is_translated_in_all_three_languages():
    tool = _tool()
    keys = {lang: _keys(lang) for lang in LANGS}
    assert keys["en"] and keys["en"] == keys["de"] == keys["zh_CN"]
    for lang in LANGS:
        assert tool.problems(lang) == [], lang
        assert (I18N / f"dupster_{lang}.qm").stat().st_size > 1000, f"{lang}.qm not compiled"


def test_every_string_in_the_code_is_in_the_ts_files(tmp_path):
    """Run lupdate on the sources: no string may be missing from the shipped files."""
    import shutil
    import subprocess
    import sys

    tool = _tool()
    exe = shutil.which("pyside6-lupdate") or str(Path(sys.executable).with_name("pyside6-lupdate"))
    if not Path(exe).exists() and shutil.which(exe) is None:
        pytest.skip("pyside6-lupdate not available")
    fresh = tmp_path / "fresh.ts"
    subprocess.run(
        [exe, "-locations", "none", *tool.sources(), "-ts", str(fresh)],
        cwd=tool.GUI,
        check=True,
        capture_output=True,
    )
    tree = ET.parse(fresh)
    in_code = {
        (ctx.findtext("name"), msg.findtext("source"), msg.findtext("comment"))
        for ctx in tree.getroot().iter("context")
        for msg in ctx.iter("message")
    }
    missing = in_code - _keys("en")
    assert not missing, f"run `python tools/i18n.py update`: {sorted(missing)[:5]}"


def test_resolve_follows_the_system_with_english_fallback():
    from dupster.ui.gui.i18n import resolve

    assert resolve("system", ["de-AT", "en-US"]) == "de"
    assert resolve("system", ["zh-Hans-CN"]) == "zh_CN"
    assert resolve("system", ["fr-FR", "ja-JP"]) == "en"
    assert resolve("de", ["zh-CN"]) == "de"
    assert resolve("klingon", []) == "en"


def test_the_bundled_chinese_font_covers_every_chinese_string(qapp):
    from PySide6.QtGui import QFont, QFontDatabase, QFontMetrics

    from dupster.ui.gui.app import CJK_FAMILY

    assert CJK_FAMILY in QFontDatabase.families()
    metrics = QFontMetrics(QFont(CJK_FAMILY))
    tree = ET.parse(I18N / "dupster_zh_CN.ts")
    text = "".join("".join(tr.itertext()) for tr in tree.getroot().iter("translation"))
    hanzi = {ch for ch in text if "\u3000" <= ch <= "\u9fff" or "\uff00" <= ch <= "\uffef"}
    assert len(hanzi) > 200
    missing = [ch for ch in sorted(hanzi) if not metrics.inFontUcs4(ord(ch))]
    assert not missing, "".join(missing)


def test_plural_forms_and_sizes_follow_the_language(make_ui, settings):
    from PySide6.QtCore import QCoreApplication

    controller, window, _ = make_ui()

    class Tr:
        @staticmethod
        def tr(text, comment, n):
            return QCoreApplication.translate("FreeSpaceDialog", text, comment, n)

    assert Tr.tr("Delete %Ln file(s) for good?", "", 1) == "Delete 1 file for good?"
    assert Tr.tr("Delete %Ln file(s) for good?", "", 5) == "Delete 5 files for good?"
    controller.setLanguage("de")
    assert Tr.tr("Delete %Ln file(s) for good?", "", 1) == "1 Datei endgültig löschen?"
    assert Tr.tr("Delete %Ln file(s) for good?", "", 3) == "3 Dateien endgültig löschen?"
    assert controller.formatSize(2_500_000) == "2,4 MB"
    assert controller.formatCount(12345) == "12.345"
    controller.setLanguage("zh_CN")
    assert Tr.tr("Delete %Ln file(s) for good?", "", 3) == "永久删除 3 个文件？"
    controller.setLanguage("en")
    assert controller.formatSize(2_500_000) == "2.4 MB"


def test_switching_language_in_settings_updates_the_visible_text(make_ui, settings):
    controller, window, warnings = make_ui()
    assert find(window, "startTitle").property("text") == "Find duplicate files, free up space"

    click(window, find(window, "settingsButton"))
    pump(300)
    click(window, find(window, "languagePicker"))
    wait_for(lambda: find(window, "languagePickerOption_2") is not None)
    click(window, find(window, "languagePickerOption_2"))
    pump(150)
    assert controller.languageCode == "de"
    assert settings.value("language") == "de"
    assert find(window, "startTitle").property("text") == "Doppelte Dateien finden, Platz schaffen"
    assert find(window, "startScanButton").property("text") == "Suche starten"

    click(window, find(window, "languagePicker"))
    wait_for(lambda: find(window, "languagePickerOption_3") is not None)
    click(window, find(window, "languagePickerOption_3"))
    pump(150)
    assert find(window, "startTitle").property("text") == "查找重复文件，释放空间"

    click(window, find(window, "languagePicker"))
    wait_for(lambda: find(window, "languagePickerOption_1") is not None)
    click(window, find(window, "languagePickerOption_1"))
    pump(150)
    assert find(window, "startTitle").property("text") == "Find duplicate files, free up space"
    assert not [w for w in warnings if "Dupster" in w], warnings


def test_the_language_choice_is_remembered(make_ui, settings):
    settings.setValue("language", "zh_CN")
    controller, window, _ = make_ui()
    assert controller.languageCode == "zh_CN"
    assert find(window, "startTitle").property("text") == "查找重复文件，释放空间"
    controller.setLanguage("en")
