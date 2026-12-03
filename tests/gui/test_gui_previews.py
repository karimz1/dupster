"""Preview support for many image formats, text files, and files with no preview."""

import io
import struct

import pytest
from PIL import Image

from dupster.ui.gui import previews


def _pil_bytes(fmt: str, size=(96, 64), color=(56, 189, 248), **kw) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, fmt, **kw)
    return buf.getvalue()


def _psd_bytes(width=40, height=30, rgb=(200, 30, 60)) -> bytes:
    """A minimal 8-bit RGB Photoshop file with an uncompressed composite image."""
    header = b"8BPS" + struct.pack(">H6xHIIHH", 1, 3, height, width, 8, 3)
    sections = struct.pack(">I", 0) * 3  # color mode data, image resources, layers
    planes = b"".join(bytes([v]) * (width * height) for v in rgb)
    return header + sections + struct.pack(">H", 0) + planes


def _tiff_two_pages() -> bytes:
    buf = io.BytesIO()
    first = Image.new("RGB", (50, 40), (255, 0, 0))
    first.save(buf, "TIFF", save_all=True, append_images=[Image.new("RGB", (20, 20), (0, 0, 255))])
    return buf.getvalue()


SVG = b'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="40"><rect width="80" height="40" fill="#0284c7"/></svg>'


def _fake_raw() -> bytes:
    """A camera RAW stand-in: binary sensor data with an embedded JPEG preview."""
    jpeg = _pil_bytes("JPEG", size=(160, 120))
    tiny = _pil_bytes("JPEG", size=(8, 8))
    return b"II*\x00" + b"\x00" * 4000 + tiny + b"\x11" * 5000 + jpeg + b"\x22" * 3000


CASES = {
    "photo.jpg": lambda: _pil_bytes("JPEG"),
    "shot.png": lambda: _pil_bytes("PNG"),
    "anim.gif": lambda: _pil_bytes("GIF"),
    "scan.bmp": lambda: _pil_bytes("BMP"),
    "web.webp": lambda: _pil_bytes("WEBP"),
    "icon.ico": lambda: _pil_bytes("ICO", size=(64, 64)),
    "pages.tiff": _tiff_two_pages,
    "design.psd": _psd_bytes,
    "logo.svg": lambda: SVG,
    "IMG_0001.CR2": _fake_raw,
}


@pytest.mark.parametrize("name", sorted(CASES))
def test_image_formats_render_a_preview(qapp, tmp_path, name):
    path = tmp_path / name
    path.write_bytes(CASES[name]())
    assert previews.preview_kind(str(path)) == "image"
    image = previews.load_preview(str(path), 256)
    assert image is not None and not image.isNull(), name
    assert max(image.width(), image.height()) <= 256


def test_tiff_uses_the_first_page(qapp, tmp_path):
    path = tmp_path / "pages.tif"
    path.write_bytes(_tiff_two_pages())
    image = previews.load_preview(str(path), 256)
    assert (image.width(), image.height()) == (50, 40)
    assert image.pixelColor(10, 10).red() > 200


def test_psd_composite_colors(qapp, tmp_path):
    path = tmp_path / "art.psd"
    path.write_bytes(_psd_bytes(rgb=(200, 30, 60)))
    color = previews.load_preview(str(path), 128).pixelColor(5, 5)
    assert (color.red(), color.green(), color.blue()) == (200, 30, 60)
    assert previews.image_dimensions(str(path)) == "40 × 30"


def test_avif_when_pillow_supports_it(qapp, tmp_path):
    from PIL import features

    if not features.check("avif"):
        pytest.skip("this Pillow build has no AVIF codec")
    path = tmp_path / "x.avif"
    path.write_bytes(_pil_bytes("AVIF"))
    assert previews.load_preview(str(path), 128) is not None


def test_heic_with_pillow_heif(qapp, tmp_path):
    if not previews.heif_available():
        pytest.skip("pillow-heif is not installed")
    path = tmp_path / "iphone.heic"
    try:
        path.write_bytes(_pil_bytes("HEIF"))
    except Exception:  # noqa: BLE001 - some libheif builds cannot encode
        pytest.skip("this libheif build cannot encode HEIF")
    assert previews.preview_kind(str(path)) == "image"
    assert previews.load_preview(str(path), 128) is not None


def test_heic_without_the_plugin_has_no_preview(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(previews, "_heif_ready", False)
    path = tmp_path / "iphone.heic"
    path.write_bytes(b"\x00\x00\x00\x18ftypheic" + b"\x00" * 100)
    assert previews.preview_kind(str(path)) == ""
    assert previews.load_preview(str(path)) is None


def test_broken_and_unknown_files_have_no_preview(qapp, tmp_path):
    broken = tmp_path / "broken.jpg"
    broken.write_bytes(b"not really a jpeg")
    assert previews.load_preview(str(broken)) is None
    raw = tmp_path / "empty.nef"
    raw.write_bytes(b"\x00" * 5000)
    assert previews.load_preview(str(raw)) is None
    for name in ("archive.zip", "movie.mp4", "data.bin", "song.mp3", "report.pdf"):
        assert previews.preview_kind(str(tmp_path / name)) == "", name


def test_text_preview_is_size_capped_and_skips_binary(tmp_path):
    code = tmp_path / "main.py"
    code.write_text("print('hi')\n" * 2000, encoding="utf-8")
    assert previews.preview_kind(str(code)) == "text"
    result = previews.read_text(str(code), max_bytes=1000, max_lines=50)
    assert result["truncated"] and result["lines"] <= 50
    assert result["text"].startswith("print('hi')")
    small = tmp_path / "data.csv"
    small.write_text("a,b\n1,2\n", encoding="utf-8")
    assert previews.read_text(str(small)) == {"text": "a,b\n1,2", "truncated": False, "lines": 2}
    binary = tmp_path / "fake.txt"
    binary.write_bytes(b"abc\x00def")
    assert previews.read_text(str(binary)) is None
    latin = tmp_path / "old.txt"
    latin.write_bytes("Caf\xe9".encode("latin-1"))
    assert previews.read_text(str(latin))["text"] == "Café"


def test_thumbnail_provider_caches_and_survives_missing_files(qapp, tmp_path):
    from PySide6.QtCore import QSize

    path = tmp_path / "p.png"
    path.write_bytes(_pil_bytes("PNG", size=(300, 200)))
    provider = previews.ThumbnailProvider(capacity=2)
    size = QSize()
    first = provider.requestImage(
        previews.thumb_url(str(path))[len("image://thumbs/") :], size, QSize(100, 100)
    )
    assert not first.isNull() and size.width() == first.width()
    calls = []
    original = previews.load_preview
    previews.load_preview = lambda *a, **k: calls.append(a) or original(*a, **k)
    try:
        provider.requestImage(
            previews.thumb_url(str(path))[len("image://thumbs/") :], QSize(), QSize(100, 100)
        )
    finally:
        previews.load_preview = original
    assert calls == []  # served from the cache
    missing = provider.requestImage("%2Fnope%2Fgone.png", QSize(), QSize(64, 64))
    assert missing.isNull()
