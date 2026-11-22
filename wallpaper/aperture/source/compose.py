"""Typeset the small, independent schedule layer over the optical master."""

import argparse
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SIZE = (1179, 2556)
ICC = (HERE / "sRGB.icc").read_bytes()
FILE = "aperture-iphone-15-pro.png"
SUPER = 2
OFFICIAL = "#F2F3FA"
SECONDARY = "#C1C5D6"
SUBMISSION = "#FFCFB7"
DIVIDER = "#7387AB"


@lru_cache
def face(size, weight):
    font = ImageFont.truetype(str(HERE / "fonts" / "Syne.ttf"), size * SUPER,
                              layout_engine=ImageFont.Layout.BASIC)
    font.set_variation_by_axes([weight])
    return font


def label(draw, text, x, y, size, weight, ink, anchor="lt"):
    draw.text((x * SUPER, y * SUPER), text, fill=ink, font=face(size, weight), anchor=anchor)


def rule(draw, points, ink, width):
    draw.line([(round(x * SUPER), round(y * SUPER)) for x, y in points],
              fill=ink, width=round(width * SUPER), joint="curve")


def icon(draw, name, x, y, ink):
    outlines = {
        "fit": (
            ((0, 11), (0, 0), (12, 0)), ((26, 0), (38, 0), (38, 11)),
            ((0, 27), (0, 38), (12, 38)), ((26, 38), (38, 38), (38, 27)),
            ((11, 19), (17, 25), (28, 13)),
        ),
        "link": (
            ((17, 23), (12, 28), (6, 28), (1, 23), (1, 17), (13, 5), (19, 5), (24, 10)),
            ((15, 27), (20, 32), (26, 32), (38, 20), (38, 14), (33, 9), (27, 9), (22, 14)),
            ((14, 24), (25, 13)),
        ),
        "send": (
            ((4, 24), (4, 36), (34, 36), (34, 24)),
            ((19, 27), (19, 1)), ((9, 11), (19, 1), (29, 11)),
        ),
    }
    for points in outlines[name]:
        rule(draw, [(x + px * 1.32, y + py * 1.32) for px, py in points], ink, 3.8)


def close_layer():
    image = Image.new("RGBA", (SIZE[0] * SUPER, SIZE[1] * SUPER))
    draw = ImageDraw.Draw(image)
    label(draw, "HANDSHAKE CLOSES", 229, 1429, 31, 648, OFFICIAL)
    label(draw, "24", 214, 1462, 285, 732, OFFICIAL)
    label(draw, "NOV", 875, 1471, 62, 694, OFFICIAL, "rt")
    label(draw, "13:29", 828, 1527, 52, 723, OFFICIAL, "rt")
    label(draw, "IST", 877, 1546, 22, 648, SECONDARY, "rt")

    rule(draw, [(666, 1587), (877, 1587)], DIVIDER, 1.2)
    label(draw, "SUBMIT 23 NOV", 877, 1604, 23, 650, SUBMISSION, "rt")
    label(draw, "18:00 IST", 877, 1638, 39, 715, SUBMISSION, "rt")
    return image.resize(SIZE, Image.Resampling.LANCZOS)


def workback_layer():
    image = Image.new("RGBA", (SIZE[0] * SUPER, SIZE[1] * SUPER))
    draw = ImageDraw.Draw(image)
    # Printed along the lower optical fold, between the collapsed stack and
    # the shortcut circles in the latest two measured transforms.
    for x, day, text, symbol in (
        (322, "20", "TEST FIT", "fit"),
        (474, "22", "VERIFY LINK", "link"),
        (646, "23", "SUBMIT", "send"),
    ):
        ink = SUBMISSION if symbol == "send" else OFFICIAL
        icon(draw, symbol, x, 2169, ink)
        label(draw, day, x + 62, 2177, 51, 718, ink)
        label(draw, text, x, 2230, 24, 647, ink)
    return image.resize(SIZE, Image.Resampling.LANCZOS)


def type_layer():
    return Image.alpha_composite(close_layer(), workback_layer())


def overlay(art):
    if art.size != SIZE:
        art = art.resize(SIZE, Image.Resampling.LANCZOS)
    return Image.alpha_composite(art.convert("RGBA"), type_layer()).convert("RGB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artwork", type=Path)
    parser.add_argument("output", nargs="?", type=Path, default=ROOT / "exports" / FILE)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(args.artwork) as art:
        overlay(art).save(args.output, format="PNG", icc_profile=ICC, compress_level=8)


if __name__ == "__main__":
    main()
