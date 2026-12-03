"""Packaging files that tools read in a particular way."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_nsis_script_has_a_utf8_bom():
    # Without it makensis reads the script as ANSI and the German and
    # Chinese installer texts turn into mojibake.
    assert (ROOT / "packaging" / "windows" / "dupster.nsi").read_bytes().startswith(b"\xef\xbb\xbf")


def test_installer_artwork_has_the_sizes_nsis_expects():
    Image = pytest.importorskip("PIL.Image")

    assert Image.open(ROOT / "packaging" / "windows" / "header.bmp").size == (150, 57)
    assert Image.open(ROOT / "packaging" / "windows" / "wizard.bmp").size == (164, 314)
    ico = Image.open(ROOT / "packaging" / "icons" / "dupster.ico")
    assert {(16, 16), (32, 32), (48, 48), (256, 256)} <= set(ico.info["sizes"])
