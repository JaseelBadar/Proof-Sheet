"""Render Bell Lap from the approved unlettered plate and font binaries."""

import argparse
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parent
SIZE = (1179, 2556)
PROFILE = (SOURCE / "sRGB.icc").read_bytes()
STOCKS = {
    "day": {
        "crop": (0, 7, 624),
        "vertical_knots": (0, 385, 970, 1590, 2078, 2458, 2556),
        "lower_source_x": (7, 145, 345, 530, 624),
        "lower_target_x": (0, 320, 630, 870, 1179),
        "burn": 0.57,
        "ink": ("#FFF2CE", "#E8D5AB", "#F7BA89"),
    },
    "night": {
        "crop": (627, 0, 567),
        "vertical_knots": (0, 475, 1000, 1620, 2087, 2467, 2556),
        "lower_source_x": (0, 145, 345, 499, 567),
        "lower_target_x": (0, 336, 646, 855, 1179),
        "burn": 0.16,
        "ink": ("#F0EEDB", "#BCD4DB", "#E5E578"),
    },
}
FONTS = {
    "label": ("IBMPlexMono-Medium.ttf", None),
    "figures": ("BarlowCondensed-Bold.ttf", None),
    "actions": ("InstrumentSans.ttf", [100, 610]),
}

# Source-pixel positions use left or right baseline anchors. Move the whole
# programme, including its rule, with this offset after a measured new import.
PROGRAMME_OFFSET = (0, 0)
PROGRAMME = (
    (228, 1451, "HANDSHAKE CLOSES", "label", 30, "ls", 1),
    (224, 1540, "24 NOV", "figures", 111, "ls", 0),
    (855, 1534, "13:29 IST", "figures", 69, "rs", 0),
    (228, 1599, "20 NOV / D−4", "figures", 30, "ls", 1),
    (228, 1647, "Test fit", "actions", 34, "ls", 0),
    (441, 1599, "22 NOV / D−2", "figures", 30, "ls", 1),
    (441, 1647, "Verify link", "actions", 34, "ls", 0),
    (660, 1599, "23 NOV / D−1", "figures", 30, "ls", 1),
    (660, 1647, "Submit target", "actions", 34, "ls", 2),
    (660, 1688, "18:00 IST", "figures", 38, "ls", 2),
)


@lru_cache
def font(role, size):
    filename, axes = FONTS[role]
    face = ImageFont.truetype(
        str(SOURCE / "fonts" / filename), size, layout_engine=ImageFont.Layout.BASIC
    )
    if axes is not None:
        face.set_variation_by_axes(axes)
    return face


def background(stock):
    spec = STOCKS[stock]
    width, height = SIZE
    origin, left, right = spec["crop"]
    source_y = (0, 180, 390, 610, 805, 1050, 1124)
    target_y = spec["vertical_knots"]
    result = Image.new("RGB", SIZE)
    with Image.open(SOURCE / "Bell-Lap-plate.png") as original:
        plate = original.convert("RGB")
        for sy, ey, dy, fy in zip(source_y, source_y[1:], target_y, target_y[1:]):
            band = plate.resize(
                (width, fy - dy), Image.Resampling.LANCZOS,
                box=(origin + left, sy, origin + right, ey),
            )
            result.paste(band, (0, dy))

    # The lower map keeps the cyclist's fore-aft and vertical scales close.
    initial = (np.array(spec["lower_source_x"]) - left) * width / (right - left)
    lower = np.array(spec["lower_target_x"])

    def horizontal_map(y):
        t = float(np.clip((y - 1730) / 355, 0, 1))
        t = t * t * (3 - 2 * t)
        return initial * (1 - t) + lower * t

    mesh = []
    for y0 in range(0, height, 28):
        y1 = min(height, y0 + 28)
        top, bottom = horizontal_map(y0), horizontal_map(y1)
        for x0 in range(0, width, 28):
            x1 = min(width, x0 + 28)
            quad = (
                np.interp(x0, top, initial), y0,
                np.interp(x0, bottom, initial), y1,
                np.interp(x1, bottom, initial), y1,
                np.interp(x1, top, initial), y0,
            )
            mesh.append(((x0, y0, x1, y1), quad))
    result = result.transform(SIZE, Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)

    # Astra's exposure adjustment leaves the text ground and rider untouched.
    pixels = np.asarray(result, dtype=np.float32)
    x = np.arange(width)[None, :]
    y = np.arange(height)[:, None]
    veil = np.clip((1425 - y) / 425, 0, 1) * (0.56 + 0.44 * np.exp(-((x - 520) / 460) ** 2))
    pixels *= (1 - veil * spec["burn"])[..., None]
    return Image.fromarray(np.rint(pixels).astype("uint8"))


def programme(stock):
    dx, dy = PROGRAMME_OFFSET
    palette = STOCKS[stock]["ink"]
    for x, y, text, role, size, anchor, ink in PROGRAMME:
        yield (x + dx, y + dy), text, font(role, size), anchor, palette[ink]


def rule(stock):
    dx, dy = PROGRAMME_OFFSET
    return (228 + dx, 1559 + dy, 855 + dx, 1559 + dy), STOCKS[stock]["ink"][1]


def compose(stock, plate=None):
    image = background(stock) if plate is None else plate.copy()
    draw = ImageDraw.Draw(image)
    line, ink = rule(stock)
    draw.line(line, fill=ink, width=2)
    for position, text, face, anchor, ink in programme(stock):
        draw.text(position, text, font=face, anchor=anchor, fill=ink)
    return image


def filename(stock):
    return f"bell-lap-{stock}-iphone-15-pro.png"


def save(image, path):
    image.save(path, format="PNG", icc_profile=PROFILE, compress_level=8)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=ROOT / "exports")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for stock in STOCKS:
        path = args.output / filename(stock)
        save(compose(stock), path)
        print(path)


if __name__ == "__main__":
    main()
