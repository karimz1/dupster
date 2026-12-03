"""Packaging files that tools read in a particular way."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_nsis_script_has_a_utf8_bom():
    # Without it makensis reads the script as ANSI and the German and
    # Chinese installer texts turn into mojibake.
    assert (ROOT / "packaging" / "windows" / "dupster.nsi").read_bytes().startswith(b"\xef\xbb\xbf")


BRANDING = ROOT / "packaging" / "windows" / "branding"
# Windows display scale -> (header, welcome/finish sidebar) pixel sizes.
ARTWORK_SIZES = {
    100: ((150, 57), (164, 314)),
    125: ((188, 71), (205, 393)),
    150: ((225, 86), (246, 471)),
    175: ((263, 100), (287, 550)),
    200: ((300, 114), (328, 628)),
    250: ((375, 143), (410, 785)),
}


@pytest.mark.parametrize("scale", sorted(ARTWORK_SIZES))
def test_installer_artwork_comes_in_an_exact_size_per_display_scale(scale):
    Image = pytest.importorskip("PIL.Image")

    header_size, wizard_size = ARTWORK_SIZES[scale]
    for name, size in (("header", header_size), ("wizard", wizard_size)):
        path = BRANDING / f"{name}-{scale}.bmp"
        image = Image.open(path)
        assert image.size == size, path.name
        assert image.mode == "RGB", path.name  # 24-bit, what NSIS loads
        assert path.read_bytes()[28:30] == (24).to_bytes(2, "little"), path.name


def test_installer_is_dpi_aware_and_ships_every_artwork_set():
    script = (ROOT / "packaging" / "windows" / "dupster.nsi").read_text(encoding="utf-8-sig")
    assert "ManifestDPIAware true" in script
    assert 'ManifestDPIAwareness "PerMonitorV2,System"' in script
    for scale in ARTWORK_SIZES:
        assert f"!insertmacro BRANDING_FOR {scale}" in script or scale == 100
    assert "branding\\wizard-${SCALE}.bmp" in script and "branding\\header-${SCALE}.bmp" in script


def test_app_icon_has_every_size_windows_asks_for():
    import struct

    data = (ROOT / "packaging" / "icons" / "dupster.ico").read_bytes()
    count = struct.unpack("<HHH", data[:6])[2]
    frames = {}
    for i in range(count):
        w, _, _, _, _, bpp, size, offset = struct.unpack(
            "<BBBBHHII", data[6 + 16 * i : 22 + 16 * i]
        )
        frames[w or 256] = (bpp, data[offset : offset + 4] == b"\x89PNG")
    assert {16, 20, 24, 32, 40, 48, 64, 96, 128, 256} <= set(frames)
    assert all(bpp == 32 for bpp, _ in frames.values())
    # Classic DIB frames below 256 px (read everywhere), PNG only for 256 px.
    assert not any(png for size, (_, png) in frames.items() if size < 256)
    assert frames[256][1]
