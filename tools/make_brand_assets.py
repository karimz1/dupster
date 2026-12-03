#!/usr/bin/env python3
"""Generate the app icons and the Windows installer artwork from the Dupster logo.

    python tools/make_brand_assets.py

Needs PySide6 (to render the SVG logo) and Pillow, both in the ``gui`` extra.
Writes:

- packaging/icons/dupster.ico   Windows exe, installer and uninstaller icon
- packaging/icons/dupster.icns  macOS app icon
- packaging/icons/dupster.png   Linux AppImage / .desktop icon (512 px)
- packaging/windows/header.bmp  NSIS header, 150x57
- packaging/windows/wizard.bmp  NSIS welcome and finish page, 164x314
"""

import io
import os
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


def gradient(size, top, bottom) -> Image.Image:
    w, h = size
    img = Image.new("RGB", size)
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        draw.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    return img


def accent_bar(img: Image.Image, box) -> None:
    x0, y0, x1, y1 = box
    draw = ImageDraw.Draw(img)
    for x in range(x0, x1):
        t = (x - x0) / max(1, x1 - x0 - 1)
        draw.line([(x, y0), (x, y1)], fill=tuple(int(a + (b - a) * t) for a, b in zip(SKY, MINT)))


def icons() -> None:
    ICONS.mkdir(parents=True, exist_ok=True)
    big = render_mark(1024)
    big.resize((512, 512), Image.Resampling.LANCZOS).save(ICONS / "dupster.png")
    sizes = [16, 20, 24, 32, 40, 48, 64, 128, 256]
    frames = [render_mark(s, padding=0.02 if s <= 32 else 0.04) for s in sizes]
    frames[-1].save(ICONS / "dupster.ico", sizes=[(s, s) for s in sizes], append_images=frames)
    big.save(ICONS / "dupster.icns")


def header() -> None:
    img = Image.new("RGB", (150, 57), WHITE)
    mark = render_mark(46, padding=0.0)
    img.paste(mark, (98, 6), mark)
    draw = ImageDraw.Draw(img)
    draw.text((8, 12), "Dupster", font=font("Bold", 19), fill=NAVY)
    draw.text((9, 35), "Duplicate File Finder", font=font("Medium", 9), fill=(71, 85, 105))
    accent_bar(img, (0, 54, 150, 57))
    img.save(WINDOWS / "header.bmp")


def wizard() -> None:
    img = gradient((164, 314), NAVY, INK)
    draw = ImageDraw.Draw(img)
    # Soft glow behind the logo.
    glow = Image.new("RGBA", (164, 314), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    for r in range(70, 0, -2):
        alpha = int(38 * (1 - r / 70))
        gdraw.ellipse([82 - r, 92 - r, 82 + r, 92 + r], fill=(*SKY, alpha))
    img.paste(glow, (0, 0), glow)
    mark = render_mark(96, padding=0.0)
    img.paste(mark, (34, 44), mark)
    title = font("Bold", 24)
    w = draw.textlength("Dupster", font=title)
    draw.text(((164 - w) / 2, 158), "Dupster", font=title, fill=WHITE)
    sub = font("Medium", 11)
    for i, line in enumerate(["Duplicate File Finder", "Safe by design"]):
        w = draw.textlength(line, font=sub)
        draw.text(((164 - w) / 2, 192 + i * 16), line, font=sub, fill=MUTED)
    accent_bar(img, (40, 236, 124, 239))
    small = font("Regular", 9)
    line = "by Karim Zouine"
    w = draw.textlength(line, font=small)
    draw.text(((164 - w) / 2, 288), line, font=small, fill=MUTED)
    img.save(WINDOWS / "wizard.bmp")


if __name__ == "__main__":
    app = QGuiApplication([])
    WINDOWS.mkdir(parents=True, exist_ok=True)
    icons()
    header()
    wizard()
    for path in sorted([*ICONS.iterdir(), *WINDOWS.glob("*.bmp")]):
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} KB")
