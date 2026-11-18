#!/usr/bin/env python3
"""Compose the illustrative Lock Screen previews and the comparison board."""
import argparse
from functools import lru_cache
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from render_wallpapers import ROOT, FONT_DIR, NATIVE, SRGB

SCALE = 3
SYSTEM = "#2C2620"
UI_LIGHT = "#F6F0E4"
UI_BODY = "#52483E"
BEZEL = "#181716"
BENCH = "#E6DED0"
UI_FONT_ROOT = ROOT / "assets" / "preview-fonts"


@lru_cache
def font(face, size, scale=3):
    if face in {"serif", "mono"}:
        name = "Newsreader.ttf" if face == "serif" else "IBMPlexMono-Medium.ttf"
        result = ImageFont.truetype(str(FONT_DIR / name), round(size * scale))
        if face == "serif":
            result.set_variation_by_axes([460, 58])
        return result
    name = {"clock": "Light", "regular": "Regular", "bold": "Semibold"}[face]
    return ImageFont.truetype(str(UI_FONT_ROOT / f"OpenSans-{name}.ttf"), round(size * scale))


def points(values):
    return tuple(round(value * SCALE) for value in values)


def path(draw, xy, color, width=1):
    draw.line([points(point) for point in xy], fill=color, width=round(width * SCALE), joint="curve")


def box(draw, xy, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(points(xy), radius=round(radius * SCALE), fill=fill,
                           outline=outline, width=round(width * SCALE))


def circle(draw, xy, fill, outline=None, width=1):
    draw.ellipse(points(xy), fill=fill, outline=outline, width=round(width * SCALE))


def text(draw, xy, copy, size, face="regular", fill=SYSTEM, anchor="ls"):
    draw.text(points(xy), copy, fill=fill, font=font(face, size), anchor=anchor)


def widget_row(draw):
    circle(draw, (134, 201, 169, 236), "#DBD0BF", "#A59580", 0.55)
    text(draw, (151.5, 219), "86", 11.8, "bold", anchor="mm")
    box(draw, (182, 201, 259, 236), 9, "#E4DBCD")
    text(draw, (192, 215), "19°", 13, "bold")
    text(draw, (192, 228), "Cloudy", 9.4, "regular", UI_BODY)


def notification(draw, y, app, heading, detail):
    box(draw, (15, y, 378, y + 69), 19, "#EEE7DA", "#DFD5C6", 0.55)
    box(draw, (28, y + 16, 52, y + 40), 7, "#D5C6B4")
    box(draw, (33, y + 21, 47, y + 35), 2.3, None, "#6F6051", 0.9)
    path(draw, [(34, y + 25), (46, y + 25)], "#6F6051", 0.75)
    text(draw, (63, y + 19), app, 10.5, "bold", UI_BODY)
    text(draw, (63, y + 38), heading, 13.6, "bold")
    text(draw, (63, y + 55), detail, 12, "regular", UI_BODY)
    text(draw, (361, y + 19), "now", 10, "regular", UI_BODY, "rs")


def shortcuts(draw):
    for x in (51, 342):
        circle(draw, (x - 23, 782, x + 23, 828), "#595147")
    for shape in (
        [(45, 796), (57, 796), (54, 801), (54, 814), (48, 814), (48, 801), (45, 796)],
        [(45, 800), (57, 800)],
    ):
        path(draw, shape, UI_LIGHT, 1.4)
    box(draw, (333, 798, 351, 811), 2.2, None, UI_LIGHT, 1.35)
    path(draw, [(336, 798), (338, 795), (345, 795), (347, 798)], UI_LIGHT, 1.25)
    circle(draw, (339, 801, 345, 807), None, UI_LIGHT, 1.3)
    box(draw, (129, 838, 264, 843), 2.5, "#65594B")


def screen(wallpaper, edition, state="stack", zoom=1):
    if zoom != 1:
        expanded = wallpaper.resize(tuple(round(v * zoom) for v in NATIVE), Image.Resampling.LANCZOS)
        x = (expanded.width - NATIVE[0]) // 2
        y = (expanded.height - NATIVE[1]) // 2
        wallpaper = expanded.crop((x, y, x + NATIVE[0], y + NATIVE[1]))
    else:
        wallpaper = wallpaper.copy()
    canvas = ImageDraw.Draw(wallpaper)
    box(canvas, (133.5, 12, 259.5, 48), 18, "#100F0F")
    circle(canvas, (236.8, 26, 246.1, 35.3), "#17191A")
    for i in range(4):
        height = 3 + i * 2.15
        box(canvas, (301.5 + i * 3.8, 31.4 - height, 304 + i * 3.8, 31.4), 0.7, "#51483D")
    box(canvas, (326, 23.1, 346.8, 31.8), 2.2, None, "#51483D", 0.8)
    box(canvas, (327.7, 24.8, 342.9, 30), 0.9, "#51483D")
    box(canvas, (347.7, 25.6, 348.6, 29.4), 0.4, "#51483D")
    box(canvas, (191.7, 67.6, 201.3, 75.8), 2.3, "#4D443B")
    box(canvas, (193.6, 62.2, 199.4, 70.7), 2.9, None, "#4D443B", 1.1)
    text(canvas, (196.5, 104), edition["display_date"], 16.7, "bold", anchor="ms")
    text(canvas, (196.5, 181), "13:37", 88, "clock", anchor="ms")
    if state != "quiet":
        widget_row(canvas)
    if state == "stack":
        box(canvas, (30, 696, 363, 762), 17, "#DBD0C1")
        box(canvas, (22, 687, 371, 755), 17, "#E1D7C9")
        notification(canvas, 677, "CALENDAR", "Tomorrow", "One upcoming event")
    if state == "list":
        notification(canvas, 520, "CALENDAR", "Tomorrow", "One upcoming event")
        notification(canvas, 597, "REMINDERS", "Daily list", "One item due today")
        notification(canvas, 674, "CALENDAR", "Week ahead", "Two upcoming events")
    shortcuts(canvas)
    return wallpaper


def device(wallpaper, edition):
    base = Image.new("RGB", points((449, 909)), BENCH)
    shadow = Image.new("L", base.size)
    box(ImageDraw.Draw(shadow), (21, 19, 431, 894), 57, 120)
    base.paste("#6C5A46", mask=shadow.filter(ImageFilter.GaussianBlur(17)))
    draw = ImageDraw.Draw(base)
    box(draw, (16, 14, 433, 892), 57, "#67605A", "#B0A49A", 0.7)
    box(draw, (18.5, 16.5, 430.5, 889.5), 55, "#2C2927", "#3B3633", 0.7)
    box(draw, (21.1, 19.4, 427.9, 886.6), 52, BEZEL)
    box(draw, (15, 125, 17.8, 151), 1.2, "#534C46")
    box(draw, (15, 175, 17.8, 224), 1.2, "#534C46")
    box(draw, (431.3, 183, 434, 253), 1.4, "#514A44")
    mask = Image.new("L", NATIVE)
    box(ImageDraw.Draw(mask), (0, 0, 392.99, 851.99), 45, 255)
    base.paste(screen(wallpaper, edition), points((28, 28)), mask)
    return base


def board(devices, output):
    width, height = 1392, 1296
    background = Image.new("RGB", (width, height), "#E6DED0")
    draw = ImageDraw.Draw(background)
    left, right = 90, width - 90
    ink, red, quiet = "#27221C", "#A22D23", "#655647"

    def mark(xy, copy, size, face, fill, anchor="ls"):
        draw.text(xy, copy, fill=fill, font=font(face, size, 1), anchor=anchor)

    mark((left, 110), "Proof Sheet", 83, "serif", ink)
    mark((left + 3, 153), "The ink recedes. The next action holds its place.", 22, "regular", quiet)
    mark((right, 78), "HANDSHAKE COUNTDOWN", 16, "mono", ink, "rs")
    mark((right, 106), "IPHONE 15 PRO · SIMULATED", 14, "mono", quiet, "rs")
    draw.line((left, 184, right, 184), fill="#A99882", width=1)

    for index, (caption, amount) in enumerate([
        ("Five days left", "19 NOV · FULL INK BAND"),
        ("One day left", "23 NOV · ONE FIFTH OF THE INK"),
    ]):
        x = [215, 761][index]
        mark((x, 245), caption, 39, "serif", ink)
        mark((x + 1, 280), amount, 14, "mono", red)
        display = devices[index].resize((418, 846), Image.Resampling.LANCZOS)
        background.paste(display, (x - 1, 307))
    draw.line((left, 1199, right, 1199), fill="#A99882", width=1)
    mark((left, 1241), "Both wallpapers are dated snapshots. Entry closes 24 Nov at 13:29 IST.",
         17, "regular", quiet)
    background.save(output, icc_profile=SRGB, optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--inspection", type=Path)
    options = parser.parse_args()
    entries = json.loads((ROOT / "editions.json").read_text())["editions"]
    devices = []
    for edition in entries:
        stem = "Proof_Sheet_05_Days" if edition["days"] == 5 else "Proof_Sheet_01_Day"
        with Image.open(options.output / f"{stem}.png") as source:
            original = source.convert("RGB")
        proof = device(original, edition)
        proof.save(options.output / f"{stem}_iPhone_Preview.png", icc_profile=SRGB, optimize=True)
        devices.append(proof)
        if options.inspection:
            options.inspection.mkdir(parents=True, exist_ok=True)
            cases = [
                ("quiet", original, 1),
                ("stack", original, 1),
                ("list", original, 1),
                ("zoom", original, 1.04),
            ]
            for name, image, zoom in cases:
                state = "stack" if name == "zoom" else name
                proof = screen(image, edition, state, zoom)
                proof.resize((393, 852), Image.Resampling.LANCZOS).save(
                    options.inspection / f"{stem}_{name}.png", icc_profile=SRGB
                )
    board(devices, options.output / "Proof_Sheet_Edition_Comparison.png")


if __name__ == "__main__":
    main()
