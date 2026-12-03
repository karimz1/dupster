#!/usr/bin/env python3
"""Generate the app icons and the Windows installer artwork from the Dupster logo.

    python tools/make_brand_assets.py

Needs PySide6 (to render the SVG logo) and Pillow, both in the ``gui`` extra.
Writes:

- packaging/icons/dupster.ico   Windows exe, installer and uninstaller icon
- packaging/icons/dupster.icns  macOS app icon
- packaging/icons/dupster.png   Linux AppImage / .desktop icon (512 px)
- packaging/windows/branding/header-<dpi>.bmp  NSIS header, 150x57 at 100 %
- packaging/windows/branding/wizard-<dpi>.bmp  NSIS welcome and finish page, 164x314 at 100 %

The installer artwork comes in one exact size per Windows display scale
(100, 125, 150, 175, 200 and 250 %); the installer picks the set for the
screen's DPI, so Windows never has to stretch a small bitmap. Each set is
drawn from the vector logo and the fonts at four times its size and scaled
down with Lanczos, never up. 24-bit BMPs, as NSIS expects.
"""

import io
import os
import struct
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QRectF, Qt  # noqa: E402
from PySide6.QtGui import QGuiApplication, QImage, QPainter  # noqa: E402
from PySide6.QtSvg import QSvgRenderer  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MARK = ROOT / "src" / "dupster" / "ui" / "gui" / "assets" / "dupster-mark.svg"
FONTS = ROOT / "src" / "dupster" / "ui" / "gui" / "assets" / "fonts"
ICONS = ROOT / "packaging" / "icons"
WINDOWS = ROOT / "packaging" / "windows"
BRANDING = WINDOWS / "branding"

# Windows display scales the installer ships artwork for (percent).
SCALES = (100, 125, 150, 175, 200, 250)
HEADER_SIZE = (150, 57)
WIZARD_SIZE = (164, 314)
SUPERSAMPLE = 4
ICON_SIZES = (16, 20, 24, 32, 40, 48, 64, 96, 128, 256)

INK = (7, 10, 16)
NAVY = (15, 23, 42)
SKY = (56, 189, 248)
MINT = (52, 211, 153)
WHITE = (248, 250, 252)
MUTED = (148, 163, 184)


def render_mark(size: int, padding: float = 0.04) -> Image.Image:
    """The logo tile, centred on a transparent square."""
    renderer = QSvgRenderer(str(MARK))
    image = QImage(size, size, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    view = renderer.defaultSize()
    inner = size * (1 - 2 * padding)
    scale = inner / max(view.width(), view.height())
    w, h = view.width() * scale, view.height() * scale
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    renderer.render(painter, QRectF((size - w) / 2, (size - h) / 2, w, h))
    painter.end()
    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "PNG")
    buffer.close()
    return Image.open(io.BytesIO(bytes(data.data()))).convert("RGBA")


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / f"Inter-{weight}.ttf"), size)


def scaled_size(size, percent: int) -> tuple:
    """The pixel size of `size` (at 100 %) at a display scale, rounded half up."""
    return tuple(int(v * percent / 100 + 0.5) for v in size)


def gradient(size, top, bottom) -> Image.Image:
    w, h = size
    img = Image.new("RGB", size)
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        draw.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    return img


def accent_bar(img: Image.Image, box) -> None:
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    draw = ImageDraw.Draw(img)
    for x in range(x0, x1):
        t = (x - x0) / max(1, x1 - x0 - 1)
        draw.line([(x, y0), (x, y1)], fill=tuple(int(a + (b - a) * t) for a, b in zip(SKY, MINT)))


def _dib_frame(img: Image.Image) -> bytes:
    """A 32-bit BGRA DIB icon frame with its AND mask (what Windows reads best below 256 px)."""
    w, h = img.size
    rgba = img.convert("RGBA")
    pixels = rgba.tobytes("raw", "BGRA", 0, -1)  # bottom-up rows
    mask_row = ((w + 31) // 32) * 4
    mask = bytearray()
    alpha = rgba.getchannel("A").transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()
    for y in range(h):
        row = bytearray(mask_row)
        for x in range(w):
            if alpha[y * w + x] == 0:
                row[x // 8] |= 0x80 >> (x % 8)
        mask += row
    header = struct.pack(
        "<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, len(pixels) + len(mask), 0, 0, 0, 0
    )
    return header + pixels + bytes(mask)


def write_ico(path: Path, frames: list) -> None:
    """A multi-size .ico: DIB frames up to 128 px, a PNG frame for 256 px."""
    blobs = []
    for img in frames:
        if img.width >= 256:
            buf = io.BytesIO()
            img.save(buf, "PNG", optimize=True)
            blobs.append(buf.getvalue())
        else:
            blobs.append(_dib_frame(img))
    out = bytearray(struct.pack("<HHH", 0, 1, len(frames)))
    offset = 6 + 16 * len(frames)
    for img, blob in zip(frames, blobs):
        w = 0 if img.width >= 256 else img.width
        h = 0 if img.height >= 256 else img.height
        out += struct.pack("<BBBBHHII", w, h, 0, 0, 1, 32, len(blob), offset)
        offset += len(blob)
    for blob in blobs:
        out += blob
    path.write_bytes(bytes(out))


def icons() -> None:
    ICONS.mkdir(parents=True, exist_ok=True)
    big = render_mark(1024)
    big.resize((512, 512), Image.Resampling.LANCZOS).save(ICONS / "dupster.png")
    # Every size is rendered from the vector logo (no resampling of a bitmap).
    frames = [render_mark(s, padding=0.02 if s <= 32 else 0.04) for s in ICON_SIZES]
    write_ico(ICONS / "dupster.ico", frames)
    big.save(ICONS / "dupster.icns")


def _finish(canvas: Image.Image, size) -> Image.Image:
    """Scale the supersampled drawing down to the exact size (Lanczos, never up)."""
    assert canvas.width >= size[0] and canvas.height >= size[1]
    return canvas.resize(size, Image.Resampling.LANCZOS).convert("RGB")


def header(percent: int = 100) -> Image.Image:
    size = scaled_size(HEADER_SIZE, percent)
    f = SUPERSAMPLE * size[0] / HEADER_SIZE[0]
    canvas = Image.new("RGB", (size[0] * SUPERSAMPLE, size[1] * SUPERSAMPLE), WHITE)
    mark = render_mark(int(round(46 * f)), padding=0.0)
    canvas.paste(mark, (int(round(98 * f)), int(round(6 * f))), mark)
    draw = ImageDraw.Draw(canvas)
    draw.text((8 * f, 12 * f), "Dupster", font=font("Bold", int(round(19 * f))), fill=NAVY)
    draw.text(
        (9 * f, 35 * f),
        "Duplicate File Finder",
        font=font("Medium", int(round(9 * f))),
        fill=(71, 85, 105),
    )
    accent_bar(canvas, (0, 54 * f, canvas.width, canvas.height))
    return _finish(canvas, size)


def wizard(percent: int = 100) -> Image.Image:
    size = scaled_size(WIZARD_SIZE, percent)
    f = SUPERSAMPLE * size[0] / WIZARD_SIZE[0]
    cw, ch = size[0] * SUPERSAMPLE, size[1] * SUPERSAMPLE
    canvas = gradient((cw, ch), NAVY, INK)
    # Soft glow behind the logo.
    glow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    cx, cy, steps = 82 * f, 92 * f, 35
    for i in range(steps, 0, -1):
        r = 70 * f * i / steps
        alpha = int(38 * (1 - i / steps))
        gdraw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*SKY, alpha))
    canvas.paste(glow, (0, 0), glow)
    mark = render_mark(int(round(96 * f)), padding=0.0)
    canvas.paste(mark, (int(round(34 * f)), int(round(44 * f))), mark)
    draw = ImageDraw.Draw(canvas)
    title = font("Bold", int(round(24 * f)))
    w = draw.textlength("Dupster", font=title)
    draw.text(((cw - w) / 2, 158 * f), "Dupster", font=title, fill=WHITE)
    sub = font("Medium", int(round(11 * f)))
    for i, line in enumerate(["Duplicate File Finder", "Safe by design"]):
        w = draw.textlength(line, font=sub)
        draw.text(((cw - w) / 2, (192 + i * 16) * f), line, font=sub, fill=MUTED)
    accent_bar(canvas, (40 * f, 236 * f, 124 * f, 239 * f))
    small = font("Regular", int(round(9 * f)))
    line = "by Karim Zouine"
    w = draw.textlength(line, font=small)
    draw.text(((cw - w) / 2, 288 * f), line, font=small, fill=MUTED)
    return _finish(canvas, size)


def installer_artwork() -> None:
    BRANDING.mkdir(parents=True, exist_ok=True)
    for percent in SCALES:
        header(percent).save(BRANDING / f"header-{percent}.bmp")
        wizard(percent).save(BRANDING / f"wizard-{percent}.bmp")


if __name__ == "__main__":
    app = QGuiApplication([])
    WINDOWS.mkdir(parents=True, exist_ok=True)
    icons()
    installer_artwork()
    for path in sorted([*ICONS.iterdir(), *BRANDING.glob("*.bmp")]):
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} KB")
