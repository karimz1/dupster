"""Thumbnails and text snippets for the review screens.

Images go through Pillow (with pillow-heif for HEIC/HEIF when installed),
camera RAW files through rawpy when installed or else their embedded JPEG
preview, and SVG through Qt. Whatever cannot be decoded simply has no
preview, so the UI leaves the preview area out instead of showing a broken box.
"""


import io
import os
import threading
from collections import OrderedDict
from typing import Optional
from urllib.parse import quote, unquote

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QImage, QImageReader
from PySide6.QtQuick import QQuickImageProvider

PIL_FORMATS = frozenset(
    ".jpg .jpeg .jpe .jfif .png .gif .bmp .dib .webp .tif .tiff .ico .psd .tga .ppm .pgm .pbm "
    ".pcx .jp2 .j2k .avif".split()
)
HEIF_FORMATS = frozenset(".heic .heif .hif".split())
RAW_FORMATS = frozenset(
    ".raw .cr2 .cr3 .nef .nrw .arw .srf .sr2 .dng .orf .rw2 .raf .pef .srw .x3f".split()
)
QT_FORMATS = frozenset(".svg .svgz".split())
TEXT_FORMATS = frozenset(
    (
        ".txt .text .md .markdown .rst .csv .tsv .json .jsonl .yaml .yml .toml .ini .cfg .conf "
        ".log .xml .html .htm .css .scss .js .mjs .cjs .ts .tsx .jsx .py .pyi .rs .go .java .kt "
        ".kts .swift .c .h .cc .cpp .hpp .cs .rb .php .pl .lua .r .sh .bash .zsh .fish .ps1 .bat "
        ".cmd .sql .gradle .properties .env .tex .srt .vtt .svelte .vue .dart .scala .ex .exs"
    ).split()
)
TEXT_MAX_BYTES = 64 * 1024
TEXT_MAX_LINES = 400
PREVIEW_MAX = 1600

_heif_ready: Optional[bool] = None
_heif_lock = threading.Lock()


def _pil():
    try:
        from PIL import Image, ImageOps

        return Image, ImageOps
    except ImportError:
        return None, None


def heif_available() -> bool:
    global _heif_ready
    with _heif_lock:
        if _heif_ready is None:
            try:
                from pillow_heif import register_heif_opener

                register_heif_opener()
                _heif_ready = _pil()[0] is not None
            except Exception:  # noqa: BLE001 - missing or broken plugin: no HEIC previews
                _heif_ready = False
        return _heif_ready


def _ext(path: str) -> str:
    return os.path.splitext(path)[1].lower()


def supports_image(path: str) -> bool:
    ext = _ext(path)
    if ext in QT_FORMATS:
        return True
    if ext in RAW_FORMATS:
        return True  # an embedded JPEG is almost always there; failure just hides it
    if _pil()[0] is None:
        return ext in {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}
    if ext in HEIF_FORMATS:
        return heif_available()
    return ext in PIL_FORMATS


def supports_text(path: str) -> bool:
    return _ext(path) in TEXT_FORMATS


def preview_kind(path: str) -> str:
    """ "image", "text" or "" when Dupster cannot show this file."""
    if supports_image(path):
        return "image"
    if supports_text(path):
        return "text"
    return ""


def thumb_url(path: str) -> str:
    return "image://thumbs/" + quote(path.replace(os.sep, "/") if os.sep != "/" else path, safe="")


def path_from_id(image_id: str) -> str:
    path = unquote(image_id.split("?", 1)[0])
    return path.replace("/", os.sep) if os.sep != "/" else path


# ---------------------------------------------------------------- decoding
def _largest_embedded_jpeg(data: bytes) -> Optional[bytes]:
    """Find the biggest JPEG stream inside a RAW file (its built-in preview)."""
    best = None
    start = data.find(b"\xff\xd8\xff")
    while start != -1:
        end = data.find(b"\xff\xd9", start + 3)
        while end != -1:
            candidate = data[start : end + 2]
            if best is None or len(candidate) > len(best):
                best = candidate
            nxt = data.find(b"\xff\xd9", end + 2)
            if nxt == -1 or nxt - start > 40 * 1024 * 1024:
                break
            end = nxt
        start = data.find(b"\xff\xd8\xff", start + 3)
    return best if best and len(best) > 2048 else None


def _raw_preview(path: str) -> Optional[bytes]:
    try:
        import rawpy  # optional

        with rawpy.imread(path) as raw:
            thumb = raw.extract_thumb()
            if thumb.format == rawpy.ThumbFormat.JPEG:
                return bytes(thumb.data)
    except Exception:  # noqa: BLE001
        pass
    try:
        with open(path, "rb") as handle:
            return _largest_embedded_jpeg(handle.read(80 * 1024 * 1024))
    except OSError:
        return None


def _pil_to_qimage(img) -> QImage:
    img = img.convert("RGBA")
    data = img.tobytes("raw", "RGBA")
    qimg = QImage(data, img.width, img.height, img.width * 4, QImage.Format.Format_RGBA8888)
    return qimg.copy()  # own the pixels before `data` goes away


def _qt_load(source, max_side: int) -> Optional[QImage]:
    reader = QImageReader(source)
    reader.setAutoTransform(True)
    size = reader.size()
    if size.isValid() and max(size.width(), size.height()) > max_side:
        reader.setScaledSize(size.scaled(max_side, max_side, Qt.AspectRatioMode.KeepAspectRatio))
    elif not size.isValid():
        reader.setScaledSize(QSize(max_side, max_side))
    image = reader.read()
    return None if image.isNull() else image


def load_preview(path: str, max_side: int = PREVIEW_MAX) -> Optional[QImage]:
    """Decode `path` into a QImage no bigger than `max_side`, or None."""
    ext = _ext(path)
    max_side = max(16, min(int(max_side or PREVIEW_MAX), PREVIEW_MAX))
    if ext in QT_FORMATS:
        return _qt_load(path, max_side)
    Image, ImageOps = _pil()
    source = path
    if ext in RAW_FORMATS:
        blob = _raw_preview(path)
        if blob is None:
            return None
        source = io.BytesIO(blob)
    elif ext in HEIF_FORMATS and not heif_available():
        return None
    if Image is None:
        return _qt_load(path, max_side) if isinstance(source, str) else None
    try:
        with Image.open(source) as img:
            # Image.open starts at the first TIFF page / GIF frame and, for PSD,
            # at the flattened composite, which is exactly what a preview needs.
            img.draft("RGB", (max_side, max_side))
            img = ImageOps.exif_transpose(img)
            img.thumbnail((max_side, max_side))
            return _pil_to_qimage(img)
    except Exception:  # noqa: BLE001 - unreadable or unsupported: no preview
        return None


def read_text(
    path: str, max_bytes: int = TEXT_MAX_BYTES, max_lines: int = TEXT_MAX_LINES
) -> Optional[dict]:
    """Return the start of a text file, or None when it looks binary."""
    try:
        with open(path, "rb") as handle:
            data = handle.read(max_bytes + 1)
    except OSError:
        return None
    truncated = len(data) > max_bytes
    data = data[:max_bytes]
    if b"\x00" in data:
        return None
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            text = data.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    lines = text.splitlines()
    if len(lines) > max_lines:
        lines, truncated = lines[:max_lines], True
    return {"text": "\n".join(lines), "truncated": truncated, "lines": len(lines)}


def image_dimensions(path: str) -> str:
    """ "W × H" of an image without decoding all of it, or ""."""
    size = QImageReader(path).size() if _ext(path) not in RAW_FORMATS else QSize()
    if not size.isValid() and _ext(path) not in RAW_FORMATS:
        Image = _pil()[0]
        if Image is not None and (_ext(path) not in HEIF_FORMATS or heif_available()):
            try:
                with Image.open(path) as img:
                    size = QSize(*img.size)
            except Exception:  # noqa: BLE001
                pass
    return f"{size.width()} × {size.height()}" if size.isValid() else ""


# ---------------------------------------------------------------- provider
class ThumbnailProvider(QQuickImageProvider):
    """`image://thumbs/<path>`: decoded on Qt's image loader threads, cached in memory."""

    def __init__(self, capacity: int = 256):
        super().__init__(
            QQuickImageProvider.ImageType.Image,
            QQuickImageProvider.Flag.ForceAsynchronousImageLoading,
        )
        self._cache: OrderedDict = OrderedDict()
        self._capacity = capacity
        self._lock = threading.Lock()

    def requestImage(self, image_id, size, requested_size):  # noqa: N802
        path = path_from_id(image_id)
        want = (
            max(requested_size.width(), requested_size.height()) if requested_size.isValid() else 0
        )
        bucket = 256 if want <= 256 else 768 if want <= 768 else PREVIEW_MAX
        try:
            st = os.stat(path)
            key = (path, st.st_mtime_ns, st.st_size, bucket)
        except OSError:
            key = None
        image = None
        if key is not None:
            with self._lock:
                image = self._cache.get(key)
                if image is not None:
                    self._cache.move_to_end(key)
            if image is None:
                image = load_preview(path, bucket)
                if image is not None:
                    with self._lock:
                        self._cache[key] = image
                        while len(self._cache) > self._capacity:
                            self._cache.popitem(last=False)
        if image is None:
            image = QImage()  # a null image puts the QML Image into Error: no preview
        if size is not None:
            size.setWidth(image.width())
            size.setHeight(image.height())
        return image
