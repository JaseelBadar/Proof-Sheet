"""Prepare phone-sized proofs with the repository's existing UI fixtures."""

import argparse
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

from compose import FILE, ICC, ROOT


def render_proof(fixtures_path, fonts, output):
    sys.path.insert(0, str(fixtures_path))
    from proof import PHASE10, fixtures, project

    def font(size, light=False, bold=False):
        name = "OpenSans-Light" if light else "OpenSans-Semibold" if bold else "OpenSans-Regular"
        return ImageFont.truetype(str(fonts / (name + ".ttf")), size)

    with Image.open(ROOT / "exports" / FILE) as file:
        art = file.convert("RGB")
    ambient = "#13151b"
    title = "#F4F4F7"
    muted = "#B8BBC8"
    output.mkdir(parents=True, exist_ok=True)
    art.resize((393, 852), Image.Resampling.LANCZOS).save(
        output / "overprint-full-canvas.jpg", quality=95, subsampling=0, icc_profile=ICC)

    sheet = Image.new("RGB", (1271, 1026), ambient)
    draw = ImageDraw.Draw(sheet)
    draw.text((26, 13), "Overprint", font=font(44, bold=True), fill=title)
    draw.text((28, 69), "iPhone 15 Pro   /   modeled 143% crop", font=font(22), fill=muted)
    descriptions = ("Clean wallpaper", "Clear Lock Screen simulation", "Collapsed stack simulation")
    results = (
        art, fixtures(project(art, PHASE10["ember"]), font, False),
        fixtures(project(art, PHASE10["ion"]), font, True),
    )
    for index, (description, image) in enumerate(zip(descriptions, results)):
        x = 26 + 413 * index
        sheet.paste(image.resize((393, 852), Image.Resampling.LANCZOS), (x, 113))
        draw.text((x, 982), description, font=font(20, bold=True), fill=title)
    sheet.save(output / "overprint-iphone-simulations.jpg", quality=94, subsampling=0, icc_profile=ICC)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures", type=Path, default=ROOT.parent / "bell-lap-vector" / "source")
    parser.add_argument("--fonts", type=Path, default=ROOT.parent / "source/assets/preview-fonts")
    parser.add_argument("--output", type=Path, default=ROOT / "review")
    args = parser.parse_args()
    render_proof(args.fixtures, args.fonts, args.output)
