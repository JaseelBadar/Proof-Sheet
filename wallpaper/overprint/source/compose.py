"""Separate the live Lock Screen from the printed schedule and illustration."""

from functools import lru_cache
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SIZE = (1179, 2556)
ICC = (HERE / "sRGB.icc").read_bytes()
FILE = "overprint-iphone-15-pro.png"
SUPER = 2
PAPER = "#FFF2DA"
ACID = "#E3FC45"
CORAL = "#FFA483"
CYAN = "#A4F0E2"


@lru_cache
def face(size, weight):
    font = ImageFont.truetype(str(HERE / "fonts/Syne.ttf"), size * SUPER, layout_engine=ImageFont.Layout.BASIC)
    font.set_variation_by_axes([weight])
    return font


def label(draw, text, x, y, size, weight, ink, anchor="lt"):
    draw.text((x * SUPER, y * SUPER), text, fill=ink, font=face(size, weight), anchor=anchor)


def rule(draw, points, ink, width):
    draw.line([(round(x * SUPER), round(y * SUPER)) for x, y in points],
              fill=ink, width=round(width * SUPER), joint="curve")


SYMBOLS = {
    "fit": (
        ((0, 13), (0, 0), (14, 0)), ((24, 0), (38, 0), (38, 13)),
        ((0, 25), (0, 38), (14, 38)), ((24, 38), (38, 38), (38, 25)),
        ((10, 19), (17, 26), (30, 12)),
    ),
    "link": (
        ((16, 24), (10, 30), (4, 30), (0, 26), (0, 20), (11, 9), (17, 9), (21, 13)),
        ((19, 27), (23, 31), (29, 31), (40, 20), (40, 14), (36, 10), (30, 10), (24, 16)),
        ((15, 25), (25, 15)),
    ),
    "submit": (
        ((4, 24), (4, 37), (34, 37), (34, 24)),
        ((19, 28), (19, 1)), ((8, 12), (19, 1), (30, 12)),
    ),
}


def print_symbol(draw, key, x, y, scale, ink):
    for outline in SYMBOLS[key]:
        rule(draw, [(x + px * scale, y + py * scale) for px, py in outline], ink, 4.3)


def close_layer():
    plate = Image.new("RGBA", (SIZE[0] * SUPER, SIZE[1] * SUPER))
    d = ImageDraw.Draw(plate)
    label(d, "HANDSHAKE CLOSES", 228, 1443, 29, 675, PAPER)
    label(d, "24", 222, 1484, 307, 721, "#AC4A78")  # Offset second ink pass.
    label(d, "24", 217, 1477, 307, 721, ACID)
    label(d, "NOV", 880, 1494, 74, 698, PAPER, "rt")
    rule(d, [(685, 1564), (880, 1564)], "#9C83DA", 1.5)
    label(d, "13:29", 880, 1581, 60, 721, PAPER, "rt")
    label(d, "IST", 880, 1636, 26, 655, CYAN, "rt")
    return plate.resize(SIZE, Image.Resampling.LANCZOS)


def workback_layer():
    plate = Image.new("RGBA", (SIZE[0] * SUPER, SIZE[1] * SUPER))
    d = ImageDraw.Draw(plate)
    for x, day, name, key, ink in (
        (322, "20", "Test fit", "fit", ACID),
        (470, "22", "Verify link", "link", CYAN),
    ):
        print_symbol(d, key, x, 2170, 1.48, ink)
        label(d, day, x + 67, 2181, 49, 709, ink)
        label(d, name, x, 2233, 26, 647, PAPER)
    print_symbol(d, "submit", 618, 2169, 1.34, CORAL)
    label(d, "18:00", 668, 2177, 38, 703, CORAL)
    label(d, "IST", 769, 2209, 17, 653, CORAL, "rt")
    label(d, "23 · Submit", 619, 2234, 24, 647, PAPER)
    return plate.resize(SIZE, Image.Resampling.LANCZOS)


def print_texture(art):
    """A fixed paper grain shared by every ink plate."""
    pixels = np.asarray(art.convert("RGB")).astype(np.int16)
    rng = np.random.default_rng(241329)
    grain = np.rint(rng.normal(0, 1.9, SIZE[::-1])).astype(np.int16)
    tint = np.rint(rng.normal(0, .65, pixels.shape)).astype(np.int16)
    return Image.fromarray(np.clip(pixels + grain[:, :, None] + tint, 0, 255).astype(np.uint8))


def composed(art):
    type_ = Image.alpha_composite(close_layer(), workback_layer())
    return Image.alpha_composite(print_texture(art).convert("RGBA"), type_).convert("RGB")


if __name__ == "__main__":
    with Image.open(sys.argv[1]) as artwork:
        composed(artwork).save(ROOT / "exports" / FILE, format="PNG", icc_profile=ICC, compress_level=8)
