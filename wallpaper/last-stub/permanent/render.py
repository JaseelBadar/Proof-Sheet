"""Render the two permanent Last Stub printing plates. Coordinates are 393 × 852."""
import argparse
from datetime import datetime, timedelta, timezone
from functools import lru_cache
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
WALLPAPER = HERE.parents[1]
DATA = json.loads((WALLPAPER / "source/editions.json").read_text(encoding="utf-8"))
PST = timezone(-timedelta(hours=8))
CLOSE = datetime.fromisoformat(DATA["cutoff"]).astimezone(PST)
TARGET = datetime.fromisoformat(DATA["submission_target"])
FIRST = datetime.fromisoformat(DATA["editions"][0]["snapshot"]).date()
FACES = {
    "display": HERE.parent / "fonts/BarlowCondensed-Bold.ttf",
    "mono": WALLPAPER / "source/assets/fonts/IBMPlexMono-Medium.ttf",
    "ui": WALLPAPER / "source/assets/preview-fonts/OpenSans-Regular.ttf",
    "light": WALLPAPER / "source/assets/preview-fonts/OpenSans-Light.ttf",
}
S = 6
NATIVE = (1179, 2556)
LEFT, RIGHT, TOP = 42, 336, 364
SEAM = TOP + 113
RAILS = (LEFT, 84, 143, 182, 246, RIGHT)
DEPTHS = (44, 56, 40, 52, 70)
PALETTES = {
    "day": dict(field="#293F89", paper="#F2D992", ink="#172338", cut="#796B4D",
                foil="#F7E8BC", tab="#FF8E64", edge="#172E67"),
    "night": dict(field="#10192A", paper="#1E2C44", ink="#EEE4CE", cut="#96A8BC",
                  foil="#293952", tab="#ECA080", edge="#8195AD"),
}
TAB_INK = "#202538"


@lru_cache(None)
def font(face, pixels):
    return ImageFont.truetype(str(FACES[face]), pixels, layout_engine=ImageFont.Layout.BASIC)


class Plate:
    def __init__(self, background):
        self.image = Image.new("RGB", (393 * S, 852 * S), background)
        self.draw = ImageDraw.Draw(self.image)

    @staticmethod
    def xy(coords):
        return tuple(round(n * S) for n in coords)

    def polygon(self, points, fill):
        self.draw.polygon([self.xy(p) for p in points], fill)

    def line(self, points, color, width=0.7):
        self.draw.line([self.xy(p) for p in points], color, round(width * S), joint="curve")

    def hole(self, x, y, radius, color):
        self.draw.ellipse(self.xy((x-radius, y-radius, x+radius, y+radius)), fill=color)

    def type(self, x, y, value, size, ink, face="display", anchor="lt"):
        self.draw.text(self.xy((x, y)), value, font=font(face, round(size * S)),
                       anchor=anchor, fill=ink)


def counterfoil(x0, x1, bottom, last):
    # A clipped keeper corner on the last tab. Ordinary coupons tear on a toothed edge.
    if last:
        return [(x0, SEAM), (x1, SEAM), (x1, bottom-5), (x1-5, bottom),
                (x0+4, bottom), (x0, bottom-4)]
    teeth = round((x1-x0) / 4.2)
    edge = [(x1 - i * (x1-x0) / (teeth*2), bottom - (i % 2) * 1.8)
            for i in range(teeth*2+1)]
    return [(x0, SEAM), (x1, SEAM), *edge]


def render(stock):
    colors = PALETTES[stock]
    field, paper, ink = (colors[k] for k in ("field", "paper", "ink"))
    p = Plate(field)
    night = stock == "night"
    face = [(LEFT, TOP), (RIGHT-6, TOP), (RIGHT, TOP+6),
            (RIGHT, SEAM), (LEFT, SEAM)]
    p.polygon(face, paper)
    if night:
        p.line(face + [face[0]], colors["edge"], 1)

    # Set the masthead on the same left/right ink rails as the closing time.
    x, r = LEFT + 11, RIGHT - 11
    for i in range(3):
        u = x + i*4.1
        p.polygon([(u, TOP+11), (u+2.8, TOP+11),
                   (u+5.6, TOP+18), (u+2.8, TOP+18)], ink)
    p.type(x+19, TOP+8, "LAST STUB", 15, ink)
    heading = "HANDSHAKE ENTRY" if night else f"HANDSHAKE  /  {CLOSE.year}"
    p.type(r, TOP+10, heading, 10.6, ink, "mono", "rt")
    p.line([(x, TOP+26), (r, TOP+26)], colors["edge"] if night else ink, 0.9)

    # Night reads like a date stamp. Only the closing numeral and keeper get
    # substantial luminous area. Day sets the whole date in one line of ink.
    month = CLOSE.strftime("%b").upper()
    if night:
        p.type(x-2, TOP+30, str(CLOSE.day), 78, ink)
        p.type(x+70, TOP+39, month, 33, ink)
        p.type(x+71, TOP+67, str(CLOSE.year), 14, colors["cut"], "mono")
    else:
        p.type(x-2, TOP+35, f"{CLOSE.day} {month}", 65, ink)
    p.type(r, TOP+43, "OFFICIAL CLOSE", 10.5, ink, "mono", "rt")
    p.type(r, TOP+59, CLOSE.strftime("%I:%M %p") + " PST", 21, ink, anchor="rt")

    p.type(x, TOP+96, "FIVE-DAY COUNTDOWN / IST", 11, ink, "mono")
    start, stop, y = x+169, r, TOP+100
    p.line([(start, y), (stop, y)], colors["cut"], 0.85)
    p.line([(stop-4, y-2), (stop, y), (stop-4, y+2)], ink, 0.95)

    for i, (x0, x1, depth) in enumerate(zip(RAILS, RAILS[1:], DEPTHS)):
        date = FIRST + timedelta(days=i)
        last = date == TARGET.date()
        bottom = SEAM + depth
        end = x1 if last else x1-1.3
        points = counterfoil(x0, end, bottom, last)
        p.polygon(points, colors["tab"] if last else colors["foil"])
        if night and not last:
            p.line(points[1:] + [points[0]], colors["edge"], 0.8)
        tab_ink = TAB_INK if last else ink
        # Five punch marks on Nov 19 taper to one on Nov 23. Each count is
        # attached to its printed date, so the plate has no mutable today state.
        for j in range(5-i):
            a = x0 + 7 + j*4.3
            p.line([(a, SEAM+8), (a+1.6, SEAM+5)], tab_ink, 1.45)
        p.type(x0+6, SEAM+12, str(date.day), 26, tab_ink)
        if last:
            p.type(end-7, SEAM+18, "Our target", 12.7, tab_ink, anchor="rt")
            p.type(x0+6, SEAM+34, "Submit", 24, tab_ink)
            p.type(x0+7, SEAM+55, TARGET.strftime("%H:%M") + " IST", 11.6, tab_ink, "mono")
        elif date.strftime("%d %b").upper() == DATA["editions"][0]["action_date"]:
            p.type(x0+6, SEAM+36, "Test fit", 14.5, ink)
        elif date.strftime("%d %b").upper() == DATA["editions"][0]["later"][0][0]:
            p.type(x0+6, SEAM+35, "Verify link", 14.5, ink)

    for u in range(LEFT+3, RIGHT-2, 6):
        p.line([(u, SEAM), (u+2.3, SEAM)], colors["cut"], 0.85)
    for u in RAILS:
        p.hole(u, SEAM, 3.5 if u in (LEFT, RIGHT) else 1.6, field)
    return p.image.resize(NATIVE, Image.Resampling.LANCZOS)


def profile():
    with Image.open(WALLPAPER / "exports/Proof_Sheet_01_Day.png") as original:
        return original.info["icc_profile"]


def filename(stock):
    return f"last-stub-permanent-{stock}-iphone.png"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE / "exports")
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    for stock in PALETTES:
        render(stock).save(out / filename(stock), icc_profile=profile(), compress_level=9)
