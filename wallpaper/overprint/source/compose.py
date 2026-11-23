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


def close_layer():
    plate = Image.new("RGBA", (SIZE[0] * SUPER, SIZE[1] * SUPER))
    d = ImageDraw.Draw(plate)
    label(d, "HANDSHAKE CLOSES", 229, 1432, 29, 680, PAPER)
    label(d, "24", 220, 1477, 280, 732, "#C25983")   # Separate, offset ink pass.
    label(d, "24", 214, 1467, 280, 732, ACID)
    label(d, "NOV", 875, 1472, 61, 697, PAPER, "rt")
    label(d, "13:29", 829, 1527, 52, 723, PAPER, "rt")
    label(d, "IST", 877, 1546, 22, 652, PAPER, "rt")
    rule(d, [(666, 1588), (877, 1588)], "#BAA0E9", 2)
    label(d, "SUBMIT 23 NOV", 877, 1602, 23, 670, CORAL, "rt")
    label(d, "18:00 IST", 877, 1635, 40, 720, PAPER, "rt")
    return plate.resize(SIZE, Image.Resampling.LANCZOS)


def workback_layer():
    plate = Image.new("RGBA", (SIZE[0] * SUPER, SIZE[1] * SUPER))
    d = ImageDraw.Draw(plate)
    for x, day, name, key, ink in (
        (322, "20", "TEST FIT", "fit", ACID),
        (474, "22", "VERIFY LINK", "link", CYAN),
        (646, "23", "SUBMIT", "submit", CORAL),
    ):
        for outline in SYMBOLS[key]:
            rule(d, [(x + px * 1.30, 2169 + py * 1.30) for px, py in outline], ink, 4.35)
        label(d, day, x + 62, 2175, 51, 716, ink)
        label(d, name, x, 2230, 23, 650, PAPER)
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
