"""Drawing primitives and shared, dated typography for Last Stub."""
from datetime import datetime, timedelta, timezone
from functools import lru_cache
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont

from framing import GRID, NATIVE


HERE = Path(__file__).resolve().parent
WALLPAPER = HERE.parents[1]
SOURCE = WALLPAPER / "source"
DATA = json.loads((SOURCE / "editions.json").read_text(encoding="utf-8"))
CLOSE = datetime.fromisoformat(DATA["cutoff"])
PACIFIC = CLOSE.astimezone(timezone(-timedelta(hours=8)))
TARGET = datetime.fromisoformat(DATA["submission_target"])
FIRST = datetime.fromisoformat(DATA["editions"][0]["snapshot"])
DAYS = tuple(FIRST + timedelta(days=i) for i in range((TARGET.date() - FIRST.date()).days + 1))
PLAN = {int(DATA["editions"][0]["action_date"][:2]): "Test fit",
        int(DATA["editions"][0]["later"][0][0][:2]): "Verify link"}
SCALE = 3

ASSETS = SOURCE / "assets"
FACES = {
    "sans": (HERE / "fonts/InstrumentSans.ttf", [100, 620]),
    "bold": (HERE / "fonts/InstrumentSans.ttf", [100, 700]),
    "serif": (ASSETS / "fonts/Newsreader.ttf", [555, 52]),
    "mono": (ASSETS / "fonts/IBMPlexMono-Medium.ttf", None),
    "ui": (ASSETS / "preview-fonts/OpenSans-Regular.ttf", None),
    "light": (ASSETS / "preview-fonts/OpenSans-Light.ttf", None),
}


@lru_cache(None)
def font(face, pixels):
    path, axes = FACES[face]
    result = ImageFont.truetype(str(path), pixels, layout_engine=ImageFont.Layout.BASIC)
    if axes is not None:
        result.set_variation_by_axes(axes)
    return result


def pixels(values):
    return tuple(round(v * SCALE) for v in values)


def rgb(color):
    return np.array(ImageColor.getrgb(color), dtype=np.float32)


def luminance(values):
    srgb = np.asarray(values, dtype=np.float64) / 255
    linear = np.where(srgb <= .04045, srgb / 12.92, ((srgb + .055) / 1.055)**2.4)
    return linear @ [.2126, .7152, .0722]


def coordinates():
    x, y = (np.arange(n, dtype=np.float32) / SCALE for n in NATIVE)
    return x[None, :], y[:, None]


def bell(x, y, cx, cy, sx, sy):
    return np.exp(-((x-cx)/sx)**2 - ((y-cy)/sy)**2)


def material(base, grain=0, seed=10):
    if grain:
        base = base + np.random.default_rng(seed).normal(0, grain, NATIVE[::-1])[..., None]
    return Image.fromarray(np.uint8(np.clip(np.rint(base), 0, 255)))


@lru_cache(None)
def profile():
    with Image.open(WALLPAPER / "exports/Proof_Sheet_01_Day.png") as original:
        return original.info["icc_profile"]


def save(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    write_png(image, path)


def write_png(image, destination):
    image.save(destination, format="PNG", icc_profile=profile(), compress_level=8)


class Print:
    def __init__(self, image):
        self.image = image
        self.draw = ImageDraw.Draw(image)
        self.content = {}

    def polygon(self, points, color):
        self.draw.polygon([pixels(point) for point in points], fill=color)

    def line(self, points, color, width=.5):
        self.draw.line([pixels(point) for point in points], fill=color,
                       width=max(1, round(width * SCALE)), joint="curve")

    def dot(self, x, y, radius, color):
        self.draw.ellipse(pixels((x-radius, y-radius, x+radius, y+radius)), fill=color)

    def text(self, x, y, value, size, color, face="sans", align="l", *, group=None):
        f = font(face, round(size * SCALE))
        anchor = align + "s"
        point = pixels((x, y))
        if group:
            bounds = self.draw.textbbox(point, value, font=f, anchor=anchor)
            l, t, r, b = bounds
            ink = Image.new("L", (r-l, b-t))
            ImageDraw.Draw(ink).text((point[0]-l, point[1]-t), value, font=f, fill=255, anchor=anchor)
            support = np.asarray(ink) >= 224
            background = luminance(np.asarray(self.image.crop(bounds))[support])
            ink_luminance = luminance(rgb(color))
            contrast = (np.maximum(background, ink_luminance)+.05) / (np.minimum(background, ink_luminance)+.05)
            self.content[value if value not in self.content else f"{group}/{value}"] = (
                group, tuple(v / SCALE for v in bounds), color, float(contrast.min()))
        self.draw.text(point, value, font=f, fill=color, anchor=anchor)


def close_date():
    return CLOSE.strftime("%d %b")


def local_time():
    return CLOSE.strftime("%H:%M IST")


def pacific_time():
    return PACIFIC.strftime("%d %b %Y · %I:%M %p PST")


def target_time():
    return TARGET.strftime("%H:%M IST")
