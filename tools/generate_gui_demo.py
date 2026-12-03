#!/usr/bin/env python3
"""Build a realistic home folder full of duplicates for desktop app demos and screenshots.

Needs Pillow (``pip install pillow``) to paint the photos.

    python tools/generate_gui_demo.py temp/demo-home
"""

import argparse
import math
import os
import random
import shutil
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

PALETTES = [
    # sky top, sky bottom, sun, mountain layers (far to near)
    ("#1E3A8A", "#F59E0B", "#FDE68A", ["#7C3AED", "#5B21B6", "#312E81"]),
    ("#0EA5E9", "#BAE6FD", "#FFFFFF", ["#64748B", "#475569", "#1E293B"]),
    ("#F97316", "#FDE047", "#FFF7ED", ["#B45309", "#92400E", "#451A03"]),
    ("#0F172A", "#6366F1", "#E0E7FF", ["#4338CA", "#3730A3", "#1E1B4B"]),
    ("#14B8A6", "#CCFBF1", "#FFFFFF", ["#0F766E", "#115E59", "#134E4A"]),
    ("#BE185D", "#FDBA74", "#FFF1F2", ["#9D174D", "#831843", "#500724"]),
    ("#38BDF8", "#E0F2FE", "#FEF9C3", ["#16A34A", "#15803D", "#14532D"]),
    ("#1F2937", "#F472B6", "#FCE7F3", ["#6B21A8", "#581C87", "#3B0764"]),
    ("#0369A1", "#7DD3FC", "#F0F9FF", ["#0E7490", "#155E75", "#083344"]),
    ("#7C2D12", "#FB923C", "#FFEDD5", ["#9A3412", "#7C2D12", "#431407"]),
    ("#4C1D95", "#C4B5FD", "#F5F3FF", ["#6D28D9", "#5B21B6", "#2E1065"]),
    ("#065F46", "#A7F3D0", "#ECFDF5", ["#047857", "#065F46", "#022C22"]),
]


def _hex(c: str) -> tuple:
    c = c.lstrip("#")
    return tuple(int(c[i : i + 2], 16) for i in (0, 2, 4))


def paint_photo(path: Path, seed: int, size=(2400, 1600)) -> None:
    rnd = random.Random(seed)
    top, bottom, sun, layers = PALETTES[seed % len(PALETTES)]
    w, h = size
    img = Image.new("RGB", size)
    draw = ImageDraw.Draw(img)
    t0, t1 = _hex(top), _hex(bottom)
    for y in range(h):
        f = y / h
        draw.line([(0, y), (w, y)], fill=tuple(int(t0[i] + (t1[i] - t0[i]) * f) for i in range(3)))
    sx, sy, sr = rnd.randint(w // 5, 4 * w // 5), rnd.randint(h // 6, h // 2), rnd.randint(60, 130)
    glow = Image.new("RGBA", size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([sx - sr * 2.2, sy - sr * 2.2, sx + sr * 2.2, sy + sr * 2.2], fill=_hex(sun) + (70,))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    img.paste(glow, (0, 0), glow)
    draw = ImageDraw.Draw(img)
    draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=_hex(sun))
    for li, color in enumerate(layers):
        base = h * (0.55 + 0.13 * li)
        amp = h * (0.16 - 0.035 * li)
        phase = rnd.random() * 10
        freq = rnd.uniform(1.5, 3.5) + li
        pts = [(0, h)]
        for x in range(0, w + 20, 20):
            y = base - amp * (
                0.6 * math.sin(x / w * freq * math.pi + phase)
                + 0.4 * math.sin(x / w * freq * 2.7 + phase * 1.7)
            )
            y += rnd.uniform(-6, 6)
            pts.append((x, y))
        pts.append((w, h))
        draw.polygon(pts, fill=_hex(color))
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    # Film grain makes the files photo sized (a few MB) and the pictures less flat.
    grain = Image.effect_noise(size, 28).convert("RGB")
    img = Image.blend(img, grain, 0.06)
    path.parent.mkdir(parents=True, exist_ok=True)
    suffix = path.suffix.lower()
    if suffix in (".heic", ".heif"):
        from pillow_heif import register_heif_opener

        register_heif_opener()
        img.save(path, "HEIF", quality=80)
    elif suffix == ".psd":
        path.write_bytes(psd_bytes(img))
    else:
        img.save(path, "JPEG", quality=95)


def psd_bytes(img) -> bytes:
    """An uncompressed 8-bit RGB Photoshop file (Pillow can read PSD but not write it)."""
    import struct

    rgb = img.convert("RGB")
    w, h = rgb.size
    header = b"8BPS" + struct.pack(">H6xHIIHH", 1, 3, h, w, 8, 3)
    planes = b"".join(band.tobytes() for band in rgb.split())
    return header + struct.pack(">I", 0) * 3 + struct.pack(">H", 0) + planes


def blob(path: Path, seed: int, size: int, header: bytes = b"") -> None:
    """A file of `size` bytes whose content depends only on `seed`. Sparse when big."""
    path.parent.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(seed)
    head = header + bytes(rnd.getrandbits(8) for _ in range(min(size, 256 * 1024) - len(header)))
    with path.open("wb") as f:
        f.write(head)
        if size > len(head):
            # Same tail bytes for equal seeds, so copies stay byte-identical.
            f.seek(size - 4096)
            f.write(bytes(random.Random(seed + 1).getrandbits(8) for _ in range(4096)))


def stamp(path: Path, when: str) -> None:
    ts = datetime.fromisoformat(when).timestamp()
    os.utime(path, (ts, ts))


def copy(src: Path, dst: Path, when: str) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    stamp(dst, when)


def build(root: Path) -> None:
    pics = root / "Pictures"
    photos = []
    trips = [
        ("Vacation 2025", "IMG_2041"),
        ("Vacation 2025", "IMG_2044"),
        ("Vacation 2025", "IMG_2057"),
        ("Vacation 2025", "IMG_2063"),
        ("Iceland Trip", "DSC_0193"),
        ("Iceland Trip", "DSC_0201"),
        ("Iceland Trip", "DSC_0218"),
        ("Family", "Sunday walk"),
        ("Family", "Beach day"),
        ("Family", "Garden party"),
        ("Wallpapers", "Mountain dusk"),
        ("Wallpapers", "Northern sky"),
    ]
    for i, (album, name) in enumerate(trips):
        p = pics / album / f"{name}.jpg"
        paint_photo(p, seed=i)
        stamp(p, f"2025-0{(i % 8) + 1}-1{i % 9} 1{i % 10}:2{i % 6}:00")
        photos.append(p)
    for i in range(10):
        p = pics / "Vacation 2025" / f"IMG_21{i:02d}.jpg"
        paint_photo(p, seed=100 + i, size=(1800, 1200))
        stamp(p, "2025-07-02 09:00:00")

    copy(photos[0], pics / "Phone Backup" / "IMG_2041.jpg", "2025-09-03 21:14:00")
    copy(photos[0], root / "Desktop" / "Sort later" / "IMG_2041 (1).jpg", "2025-11-20 08:40:00")
    copy(photos[1], pics / "Phone Backup" / "IMG_2044.jpg", "2025-09-03 21:14:00")
    copy(photos[2], pics / "Phone Backup" / "IMG_2057.jpg", "2025-09-03 21:15:00")
    copy(photos[2], root / "Downloads" / "IMG_2057 copy.jpg", "2025-10-11 17:02:00")
    copy(photos[3], pics / "Phone Backup" / "IMG_2063.jpg", "2025-09-03 21:15:00")
    copy(photos[4], root / "Desktop" / "DSC_0193.jpg", "2025-08-22 12:30:00")
    copy(photos[5], pics / "Iceland Trip" / "Best of" / "DSC_0201.jpg", "2025-08-25 19:00:00")
    copy(photos[5], root / "Downloads" / "DSC_0201 (2).jpg", "2025-10-01 10:00:00")
    copy(photos[6], pics / "Iceland Trip" / "Best of" / "DSC_0218.jpg", "2025-08-25 19:00:00")
    copy(photos[7], root / "Downloads" / "WhatsApp Image 2025-06-14.jpeg", "2025-06-15 08:12:00")
    copy(photos[8], root / "Downloads" / "WhatsApp Image 2025-07-02.jpeg", "2025-07-03 18:45:00")
    copy(photos[8], root / "Desktop" / "Sort later" / "Beach day.jpg", "2025-11-20 08:41:00")
    copy(photos[9], pics / "Phone Backup" / "Garden party.jpg", "2025-09-03 21:16:00")
    copy(photos[10], root / "Desktop" / "Wallpaper.jpg", "2025-03-01 10:00:00")
    copy(photos[11], root / "Documents" / "Old laptop" / "Northern sky.jpg", "2024-12-24 16:00:00")

    # iPhone photo (HEIC) and a Photoshop mock-up, each with a copy.
    heic = pics / "iPhone" / "IMG_4471.HEIC"
    paint_photo(heic, seed=7, size=(1600, 1200))
    stamp(heic, "2025-06-14 18:02:00")
    copy(heic, root / "Downloads" / "IMG_4471.HEIC", "2025-06-20 09:00:00")
    psd = root / "Documents" / "Design" / "Poster mock-up.psd"
    paint_photo(psd, seed=3, size=(1400, 1000))
    stamp(psd, "2025-03-10 14:00:00")
    copy(psd, root / "Desktop" / "Poster mock-up final.psd", "2025-03-12 10:00:00")

    # Text files: a recipe and a spreadsheet export, each saved twice.
    recipe = root / "Documents" / "Recipes" / "Pancakes.md"
    recipe.parent.mkdir(parents=True, exist_ok=True)
    recipe.write_text(
        "# Fluffy pancakes\n\nServes 4 · 25 minutes\n\n## Ingredients\n\n"
        "- 200 g flour\n- 2 tsp baking powder\n- 1 pinch of salt\n- 2 tbsp sugar\n"
        "- 2 eggs\n- 300 ml milk\n- 30 g melted butter\n\n## Steps\n\n"
        "1. Whisk flour, baking powder, salt and sugar.\n"
        "2. Beat the eggs with the milk and butter, then stir into the dry mix.\n"
        "3. Rest the batter for 10 minutes.\n"
        "4. Cook ladlefuls in a hot pan, 2 minutes per side, until golden.\n"
        "5. Serve with berries and maple syrup.\n",
        encoding="utf-8",
    )
    stamp(recipe, "2024-10-03 19:00:00")
    copy(recipe, root / "Downloads" / "Pancakes.md", "2025-02-14 08:00:00")
    budget = root / "Documents" / "Budget 2025.csv"
    rows = ["Month,Rent,Groceries,Transport,Fun"] + [
        f"{m},950,{310 + i * 7},{62 + i},{120 + (i * 13) % 90}"
        for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())
    ]
    budget.write_text("\n".join(rows) + "\n", encoding="utf-8")
    stamp(budget, "2025-01-02 10:00:00")
    copy(budget, root / "Desktop" / "Sort later" / "Budget 2025.csv", "2025-06-01 10:00:00")

    docs = root / "Documents"
    pdf = b"%PDF-1.7\n"
    for name, seed, size, dst, when in [
        (
            "Taxes/Tax return 2024.pdf",
            11,
            2_400_000,
            "Downloads/Tax return 2024 (1).pdf",
            "2025-04-30 11:00:00",
        ),
        (
            "Contracts/Rental agreement.pdf",
            12,
            860_000,
            "Desktop/Rental agreement.pdf",
            "2025-02-11 09:30:00",
        ),
        (
            "Work/Quarterly report Q3.pptx",
            13,
            14_500_000,
            "Downloads/Quarterly report Q3.pptx",
            "2025-10-14 15:20:00",
        ),
        (
            "Recipes/Grandma's cookbook.pdf",
            14,
            5_200_000,
            "Desktop/Sort later/cookbook.pdf",
            "2025-11-02 20:10:00",
        ),
    ]:
        src = docs / name
        blob(src, seed, size, header=pdf if name.endswith(".pdf") else b"PK\x03\x04")
        stamp(src, "2025-01-15 10:00:00")
        copy(src, root / dst, when)

    blob(
        root / "Videos" / "Birthday party.mp4", 21, 186_000_000, header=b"\x00\x00\x00\x20ftypmp42"
    )
    stamp(root / "Videos" / "Birthday party.mp4", "2025-05-18 19:30:00")
    copy(
        root / "Videos" / "Birthday party.mp4",
        root / "Desktop" / "Birthday party (copy).mp4",
        "2025-08-01 10:00:00",
    )
    blob(root / "Videos" / "Drone flight.mov", 22, 92_000_000, header=b"\x00\x00\x00\x14ftypqt  ")
    stamp(root / "Videos" / "Drone flight.mov", "2025-08-19 07:10:00")
    copy(
        root / "Videos" / "Drone flight.mov",
        root / "Pictures" / "Iceland Trip" / "Drone flight.mov",
        "2025-08-25 19:05:00",
    )
    copy(
        root / "Videos" / "Drone flight.mov",
        root / "Downloads" / "Drone flight (1).mov",
        "2025-09-10 13:40:00",
    )

    for i, title in enumerate(["01 - Sunrise.mp3", "02 - Open Roads.mp3", "03 - Night Drive.flac"]):
        src = root / "Music" / "Road Trip Mix" / title
        blob(src, 30 + i, 7_000_000 + i * 900_000, header=b"ID3\x04")
        stamp(src, "2024-11-05 18:00:00")
        if i < 2:
            copy(src, root / "Downloads" / "music" / title, "2025-06-30 22:00:00")

    blob(root / "Downloads" / "app-installer-4.2.zip", 41, 48_000_000, header=b"PK\x03\x04")
    stamp(root / "Downloads" / "app-installer-4.2.zip", "2025-09-01 09:00:00")
    copy(
        root / "Downloads" / "app-installer-4.2.zip",
        root / "Downloads" / "app-installer-4.2 (1).zip",
        "2025-09-01 09:02:00",
    )

    for i in range(40):
        blob(root / "Documents" / "Notes" / f"note-{i:02d}.txt", 500 + i, 2_000 + i * 37)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    if args.root.exists():
        shutil.rmtree(args.root)
    build(args.root)
    print(args.root)


if __name__ == "__main__":
    main()
