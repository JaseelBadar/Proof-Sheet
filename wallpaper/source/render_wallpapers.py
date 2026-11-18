#!/usr/bin/env python3
"""Build two layered SVG masters and native, sRGB iPhone wallpapers."""
import argparse
import base64
from datetime import datetime, timedelta
from html import escape
import json
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageCms

ROOT = Path(__file__).resolve().parent
SCREEN = (393, 852)
NATIVE = (1179, 2556)
LEFT = 28
RIGHT = 365
WIDTH = RIGHT - LEFT
PAPER = "#F2ECDE"
TEXT = "#29241D"
SECONDARY = "#5D5244"
RED = "#A22D23"
RULE = "#8D7D67"
TROUGH = "#E8E0D1"
FONT_DIR = ROOT / "assets" / "fonts"
SRGB = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()


def generate_swatches():
    materials = ROOT / "assets" / "materials"
    materials.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(22019)
    width, height = 786, 1704
    fine_fiber = rng.normal(0, 1.25, (height, width))
    clouds = rng.normal(127, 19, (55, 29)).clip(0, 255).astype("uint8")
    low = np.asarray(Image.fromarray(clouds).resize((width, height), Image.Resampling.BICUBIC),
                     dtype="float32")
    y, x = np.ogrid[0:height, 0:width]
    broad = 1.25 - 2.8 * (y / height) - 1.45 * ((x - width / 2) / (width / 2)) ** 2
    luminance = fine_fiber + (low - 127) * 0.035 + broad
    stock = np.rint(np.array([242, 236, 222]) + luminance[..., None]).clip(0, 255).astype("uint8")
    Image.fromarray(stock).save(materials / "uncoated-stock.png", optimize=True)

    ink_noise = rng.normal(0, 1.4, (76, 1348))
    shallow_pressure = np.linspace(1.6, -1.6, 76).reshape(-1, 1)
    ink = np.rint(np.array([162, 45, 35]) + (ink_noise + shallow_pressure)[..., None])
    Image.fromarray(ink.clip(0, 255).astype("uint8")).save(
        materials / "vermilion-ink.png", optimize=True)
    return materials


def svg_text(copy, x, y, size, *, face="serif", color=TEXT, anchor="start",
             weight=500, optical=28, tracking=0):
    family = "Newsreader" if face == "serif" else "IBM Plex Mono"
    variation = f"font-variation-settings:'wght' {weight},'opsz' {optical};" if face == "serif" else ""
    return (f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" '
            f'font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'letter-spacing="{tracking}" style="{variation}">'
            f'{escape(copy)}</text>')


def label(copy, x, y, size=11.3, *, color=SECONDARY, anchor="start", tracking=0.62):
    return svg_text(copy, x, y, size, face="mono", color=color, anchor=anchor, tracking=tracking)


def rect(x, y, width, height, fill):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{fill}"/>'


def line(x1, y1, x2, y2, color=RULE, width=0.6):
    return (f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" '
            f'stroke-width="{width}" fill="none"/>')


def layer(identifier, title, items):
    return (f'<g id="{identifier}" inkscape:groupmode="layer" inkscape:label="{title}">\n'
            + "\n".join(items) + "\n</g>")


def texture(path, x, y, width, height, clip=None):
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    clip_attr = f' clip-path="url(#{clip})"' if clip else ""
    return (f'<image x="{x}" y="{y}" width="{width}" height="{height}" '
            f'preserveAspectRatio="none"{clip_attr} xlink:href="data:image/png;base64,{data}"/>')


def artwork(edition, cutoff, materials, split_band=False):
    snapshot = datetime.fromisoformat(edition["snapshot"])
    days = edition["days"]
    assert 0 <= days <= 5 and cutoff - snapshot == timedelta(days=days)
    unit = "Day left" if days == 1 else "Days left"
    as_of = snapshot.strftime("%d %b").upper()
    time = snapshot.strftime("%H:%M")
    close = cutoff.strftime("%d %b · %H:%M IST")
    ink_end = LEFT + max(0.8, WIDTH * days / 5)
    band_y = 429
    band_height = 17 if not split_band else 65
    defs = (f'<defs><clipPath id="ink-print">{rect(LEFT, band_y, ink_end - LEFT, band_height, RED)}'
            f'</clipPath><clipPath id="exposed-paper">'
            f'{rect(ink_end, band_y, RIGHT - ink_end, band_height, PAPER)}</clipPath></defs>')

    stock = layer("stock", "01 Paper stock", [
        rect(0, 0, *SCREEN, PAPER),
        texture(materials / "uncoated-stock.png", 0, 0, *SCREEN),
    ])

    countdown = layer("countdown", "02 Countdown and cutoff", [
        label("HANDSHAKE ENTRY", LEFT, 260, 11.9, color=TEXT, tracking=1.48),
        line(LEFT, 272.5, RIGHT, 272.5, TEXT, 0.85),
        svg_text(f"{days:02}", 22.7, 379.2, 139, color=RED, weight=450, optical=72, tracking=-2.8),
        svg_text(unit, 209, 315.3, 31.5, weight=500, optical=40, tracking=-0.38),
        label(f"AS OF {as_of}", 210, 340.5, 12, tracking=0.48),
        label(f"{time} IST", 210, 358.5, 12, tracking=0.48),
        line(LEFT, 386.5, RIGHT, 386.5),
        label("ENTRY CLOSES", LEFT, 411.3, 11.6, tracking=0.75, color=TEXT),
        svg_text(close, RIGHT, 412.9, 24.4, anchor="end", weight=550, optical=28, tracking=-0.16),
    ])

    band = [
        rect(LEFT, band_y, WIDTH, band_height, TROUGH),
        line(LEFT, band_y + 0.28, RIGHT, band_y + 0.28, "#C5B59F", 0.55),
        texture(materials / "vermilion-ink.png", LEFT, band_y, WIDTH, band_height, "ink-print"),
    ]
    if not split_band:
        for day in range(1, 5):
            x = LEFT + WIDTH * day / 5
            tick = PAPER if day < days else "#AF9C82"
            if day != days:
                band.append(line(x, band_y + band_height - 5, x, band_y + band_height, tick, 0.56))
    ink = layer("ink", "03 Receding ink", band)

    if split_band:
        action = layer("action", "04 Action on split ink", [
            '<g clip-path="url(#exposed-paper)">',
            label("NEXT ACTION", LEFT + 10, 451, 11.5),
            svg_text(edition["action"], LEFT + 10, 482.5, 31.8, weight=540, optical=28),
            '</g><g clip-path="url(#ink-print)">',
            label("NEXT ACTION", LEFT + 10, 451, 11.5, color=PAPER),
            svg_text(edition["action"], LEFT + 10, 482.5, 31.8, color=PAPER, weight=540, optical=28),
            '</g>',
        ])
    else:
        action = layer("action", "04 Next action", [
            label("NEXT ACTION", LEFT, 467.5, 11.7, color=RED, tracking=0.78),
            label(edition["action_date"], RIGHT, 467.5, 11.7, color=TEXT, anchor="end", tracking=0.45),
            svg_text(edition["action"], LEFT - 0.8, 503, 33.2, weight=550, optical=32, tracking=-0.35),
            line(LEFT, 517.5, RIGHT, 517.5, TEXT, 0.78),
        ])

    rows = []
    for index, (date, task) in enumerate(edition["later"]):
        y = 540 + 27 * index
        rows.extend([
            label(date, LEFT, y, 11.1, tracking=0.35),
            svg_text(task, 174, y + 1, 19, weight=510, optical=21),
            line(LEFT, y + 10, RIGHT, y + 10, "#B7A891", 0.52),
        ])
    plan = layer("plan", "05 Remaining milestones", rows)
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
            f'width="{NATIVE[0]}" height="{NATIVE[1]}" viewBox="0 0 393 852" '
            'color-interpolation="sRGB">\n'
            f'<title>Proof Sheet · {days} {unit.lower()}</title>\n'
            f'<desc>Handshake entry planning snapshot dated {snapshot.isoformat()}.</desc>\n'
            + "\n".join([defs, stock, countdown, ink, action, plan]) + "\n</svg>\n")


def render_svg(svg, png):
    with tempfile.TemporaryDirectory(prefix="proof-fontconfig-") as config:
        fontconfig = Path(config) / "fonts.conf"
        fontconfig.write_text(
            '<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">'
            f'<fontconfig><dir>{escape(str(FONT_DIR))}</dir>'
            f'<cachedir>{escape(config)}</cachedir></fontconfig>',
            encoding="utf-8",
        )
        environment = dict(os.environ, FONTCONFIG_FILE=str(fontconfig))
        subprocess.run(["inkscape", str(svg), "--export-area-page", "--export-overwrite",
                        f"--export-filename={png}"], check=True, env=environment)
    with Image.open(png) as rendered:
        assert rendered.size == NATIVE
        rgb = rendered.convert("RGB")
    rgb.save(png, icc_profile=SRGB, optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--split-band-test", action="store_true")
    args = parser.parse_args()
    target = args.output.resolve()
    target.mkdir(parents=True, exist_ok=True)
    master_dir = ROOT / "layouts" if not args.split_band_test else target
    master_dir.mkdir(exist_ok=True)
    data = json.loads((ROOT / "editions.json").read_text(encoding="utf-8"))
    cutoff = datetime.fromisoformat(data["cutoff"])
    assert cutoff - datetime.fromisoformat(data["submission_target"]) == timedelta(hours=19, minutes=29)
    materials = generate_swatches()
    for edition in data["editions"]:
        stem = f'Proof_Sheet_{edition["days"]:02d}_Days' if edition["days"] != 1 else "Proof_Sheet_01_Day"
        svg = master_dir / f"{stem}.svg"
        svg.write_text(artwork(edition, cutoff, materials, args.split_band_test), encoding="utf-8")
        render_svg(svg, target / f"{stem}.png")


if __name__ == "__main__":
    main()
