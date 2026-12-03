#!/usr/bin/env python3
"""Build the small Chinese fallback font that ships with the desktop app.

Takes Noto Sans CJK SC (SIL Open Font License) and keeps only the characters
the app needs: everything in the Chinese translation plus the 3,755 most common
Hanzi (GB2312 level 1), so folder and file names usually render too. Qt still
falls back to system fonts for anything rarer.

    pip install fonttools
    python tools/make_cjk_font.py [/path/NotoSansCJK-Regular.ttc] [/path/NotoSansCJK-Bold.ttc]
"""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTCollection, TTFont

ROOT = Path(__file__).resolve().parents[1]
GUI = ROOT / "src" / "dupster" / "ui" / "gui"
OUT = GUI / "assets" / "fonts"
FAMILY = "Dupster Sans SC"
DEFAULTS = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
]


def wanted_text() -> str:
    chars = set()
    tree = ET.parse(GUI / "i18n" / "dupster_zh_CN.ts")
    for tr in tree.getroot().iter("translation"):
        chars.update("".join(tr.itertext()))
    for hi in range(0xB0, 0xD8):  # GB2312 level 1
        for lo in range(0xA1, 0xFF):
            try:
                chars.add(bytes([hi, lo]).decode("gb2312"))
            except UnicodeDecodeError:
                pass
    chars.update(chr(c) for c in range(0x3000, 0x3040))  # CJK punctuation
    chars.update(chr(c) for c in range(0xFF00, 0xFFF0))  # full-width forms
    return "".join(sorted(chars))


def load_sc(path: str) -> TTFont:
    if path.endswith(".ttc"):
        for font in TTCollection(path).fonts:
            if "SC" in font["name"].getDebugName(1):
                return font
        raise SystemExit(f"no SC face in {path}")
    return TTFont(path)


def build(path: str, style: str) -> Path:
    font = load_sc(path)
    options = subset.Options()
    options.name_IDs = ["*"]
    options.layout_features = ["*"]
    options.hinting = False
    sub = subset.Subsetter(options)
    sub.populate(text=wanted_text())
    sub.subset(font)
    name = font["name"]
    for rec in list(name.names):
        if rec.nameID in (1, 16):
            rec.string = FAMILY
        elif rec.nameID == 4:
            rec.string = f"{FAMILY} {style}"
        elif rec.nameID == 6:
            rec.string = f"DupsterSansSC-{style}"
    out = OUT / f"DupsterSansSC-{style}.otf"
    font.save(out)
    return out


if __name__ == "__main__":
    paths = sys.argv[1:] or DEFAULTS
    for path, style in zip(paths, ["Regular", "Bold"]):
        out = build(path, style)
        print(f"{out.name}: {out.stat().st_size // 1024} KB")
