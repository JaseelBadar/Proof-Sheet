"""Render the Last Stub candidate editions. Run with Python 3 and Pillow.

The original Proof Sheet edition data supplies all dated commitments.
Coordinates use a 393-unit-wide drawing surface. Android gets its own composition.
"""
from datetime import datetime, timedelta
from functools import lru_cache
from pathlib import Path
from random import Random
import json

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "source"
EDITIONS = json.loads((SOURCE / "editions.json").read_text(encoding="utf-8"))
FONTS = {
    "bold": HERE / "fonts/BarlowCondensed-Bold.ttf",
    "mono": SOURCE / "assets/fonts/IBMPlexMono-Medium.ttf",
}
PALETTES = {
    "day": ("#293FA1", "#FFE071", "#191C32", "#FF7953", "#182969"),
    "night": ("#11162E", "#343951", "#FFF0C2", "#FF9C78", "#090C19"),
}
DEVICES = {"iphone": (1179, 2556, 250), "android": (1080, 2400, 266)}
ORDINARY_TAB = {"day": "#F8E7A1", "night": "#494F6B"}
SCALE = 4
with Image.open(SOURCE.parent / "exports/Proof_Sheet_01_Day.png") as original:
    PROFILE = original.info["icc_profile"]


@lru_cache(None)
def font(face, size):
    return ImageFont.truetype(str(FONTS[face]), round(size * SCALE))


def daily_editions():
    first, last = EDITIONS["editions"]
    cutoff = datetime.fromisoformat(EDITIONS["cutoff"])
    link_due, link_action = first["later"][0]
    for days in range(5, 0, -1):
        snapshot = cutoff - timedelta(days=days)
        if days >= 4:
            action, due = first["action"], first["action_date"]
        elif days >= 2:
            action, due = link_action, link_due
        else:
            action, due = last["action"], last["action_date"]
        yield {"days": days, "snapshot": snapshot.isoformat(), "action": action, "action_date": due}


def render(edition, device, light):
    width, height, top = DEVICES[device]
    field, stock, ink, tab, shadow = PALETTES[light]
    image = Image.new("RGB", (393 * SCALE, round(height / width * 393 * SCALE)), field)
    draw = ImageDraw.Draw(image)
    days = edition["days"]

    def box(points):
        return tuple(round(value * SCALE) for value in points)

    def rect(x1, y1, x2, y2, color):
        draw.rectangle(box((x1, top + y1, x2, top + y2)), fill=color)

    def circle(x, y, radius, color):
        draw.ellipse(box((x-radius, top+y-radius, x+radius, top+y+radius)), fill=color)

    def label(x, y, value, size, face="mono", color=ink, anchor="lt"):
        draw.text(box((x, top+y)), value, fill=color, font=font(face, size), anchor=anchor)

    left, right, seam, end = 24, 369, 239, 282
    step = (right-left) / 5

    # A flat second impression gives the cut edge depth, including the missing tabs.
    for dx, dy, body_color, tab_color in [(2, 4, shadow, shadow), (0, 0, stock, tab)]:
        rect(left+dx, dy, right+dx, seam+dy, body_color)
        for n in range(5):
            x = left + n*step + dx
            if n < days:
                color = ORDINARY_TAB[light] if n and dx == 0 else tab_color
                rect(x, seam+dy, x+step, end+dy, color)
            else:
                # The spent counterfoil retains the teeth of the perforation.
                for tooth in range(8):
                    tx = x + tooth * step/8
                    draw.polygon([box((tx, top+seam+dy)), box((tx+step/16, top+seam+dy+2.8)),
                                  box((tx+step/8, top+seam+dy))], fill=body_color)

    # Sparse, short fibers are confined to the stock. System-owned space stays quiet.
    rng = Random(7)
    fleck = "#F5D76E" if light == "day" else "#3B4058"
    for _ in range(2900):
        x, y = rng.uniform(left+1, right-1), rng.uniform(1, seam-1)
        draw.line(box((x, top+y, x+rng.uniform(.2, 1.1), top+y)), fill=fleck, width=1)

    # The imprint and metadata share one rail with the deadline and next action.
    for i in range(3):
        x = 39 + i*4
        draw.polygon([box((x, top+15)), box((x+2.5, top+15)), box((x+5.5, top+24)),
                      box((x+3, top+24))], fill=ink)
    label(59, 15, "HANDSHAKE ENTRY", 12)
    label(354, 15, edition["snapshot"][8:10] + " NOV 2026", 12, anchor="rt")
    rect(39, 35, 354, 36, ink)

    label(35, 45, f"{days:02}", 135, "bold")
    label(206, 55, "DAY LEFT" if days == 1 else "DAYS LEFT", 33, "bold")
    label(207, 101, "AS OF 13:29 IST", 12)
    rect(39, 149, 354, 150, ink)
    label(39, 162, "ENTRY CLOSES", 12)
    label(354, 156, "24 NOV · 13:29 IST", 23, "bold", anchor="rt")
    label(39, 192, "NEXT ACTION", 12)
    label(354, 192, edition["action_date"], 12, anchor="rt")
    label(38, 207, edition["action"], 28, "bold")

    for n in range(days):
        x = left + n*step
        for cut in range(8):
            rect(x+cut*step/8+2, seam-.5, x+cut*step/8+5, seam+.8, field)
        if n:
            for y in range(seam+5, end, 6):
                rect(x-.5, y, x+.5, y+2, field)
        if n:
            label(x+step/2, seam+16, f"{23-n} NOV", 12.5, color=ink, anchor="mt")
        else:
            label(x+step/2, seam+6, "SUBMIT", 18, face="bold", color="#221C30", anchor="mt")
            label(x+step/2, seam+25, "23 NOV", 12, color="#221C30", anchor="mt")
        circle(x, end, 3, field)
    circle(left+days*step, end, 3, field)
    circle(left, seam, 6, field)
    circle(right, seam, 6, field)

    result = image.resize((width, height), Image.Resampling.LANCZOS)
    stem = f"last-stub-{days:02}-{light}-{device}"
    result.save(HERE / "exports" / f"{stem}.png", optimize=True, icc_profile=PROFILE)
    # Inline previews have independent response headers and a smaller decoding cost.
    result.thumbnail((650, 1500), Image.Resampling.LANCZOS)
    result.save(HERE / "previews" / f"{stem}.webp", lossless=True, method=6)


if __name__ == "__main__":
    for folder in ("exports", "previews"):
        (HERE / folder).mkdir(exist_ok=True)
    schedule = list(daily_editions())
    module = "// Generated with the dated wallpaper prints by render.py.\nexport default "
    (HERE / "editions.mjs").write_text(module + json.dumps(schedule, indent=2) + ";\n", encoding="utf-8", newline="\n")
    for entry in schedule:
        for platform in DEVICES:
            for palette in PALETTES:
                render(entry, platform, palette)
