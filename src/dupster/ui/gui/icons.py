"""Tinted SVG icons for QML: ``image://icons/<name>?<color>``.

The icons are Lucide line icons (ISC, see assets/icons/LICENSE.txt) drawn with
``currentColor``, so any colour from the theme can be requested at any size and
the result stays crisp on every display.
"""

from functools import cache
from pathlib import Path

from PySide6.QtCore import QByteArray, QRectF, QSize, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtQuick import QQuickImageProvider
from PySide6.QtSvg import QSvgRenderer

ICON_DIR = Path(__file__).resolve().parent / "assets" / "icons"


@cache
def _svg_source(name: str) -> str:
    path = ICON_DIR / f"{name}.svg"
    if not path.is_file():
        path = ICON_DIR / "file.svg"
    return path.read_text(encoding="utf-8")


def _split_color(color: str) -> tuple:
    """Return ("#rrggbb", opacity) for "rrggbb", "aarrggbb" or a named colour."""
    value = color.strip().lstrip("#")
    if len(value) == 8 and all(c in "0123456789abcdefABCDEF" for c in value):
        return "#" + value[2:], int(value[:2], 16) / 255.0
    if len(value) in (3, 6) and all(c in "0123456789abcdefABCDEF" for c in value):
        return "#" + value, 1.0
    return (value or "black"), 1.0


def render_icon(name: str, color: str, size: QSize) -> QImage:
    rgb, opacity = _split_color(color)
    svg = _svg_source(name).replace("currentColor", rgb)
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    width = size.width() if size.width() > 0 else 48
    height = size.height() if size.height() > 0 else width
    image = QImage(width, height, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setOpacity(opacity)
    renderer.render(painter, QRectF(0, 0, width, height))
    painter.end()
    return image


class IconProvider(QQuickImageProvider):
    def __init__(self):
        super().__init__(QQuickImageProvider.ImageType.Image)

    def requestImage(self, icon_id: str, size: QSize, requested: QSize) -> QImage:  # noqa: N802
        name, _, color = icon_id.partition("?")
        image = render_icon(name, color, requested)
        if size is not None:
            size.setWidth(image.width())
            size.setHeight(image.height())
        return image
