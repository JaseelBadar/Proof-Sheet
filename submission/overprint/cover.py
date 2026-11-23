"""Render the Handshake cover from the approved, clean Overprint artwork."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "wallpaper" / "overprint"
SIZE = (1600, 900)
INK, CREAM, LIME, CORAL = "#19143c", "#fff3dc", "#e3fc45", "#ffa483"


def syne(size, weight):
    font = ImageFont.truetype(str(ART / "source/fonts/Syne.ttf"), size,
                              layout_engine=ImageFont.Layout.BASIC)
    font.set_variation_by_axes([weight])
    return font


def build_cover(output):
    with Image.open(ART / "exports/overprint-iphone-15-pro.png") as file:
        artwork = file.convert("RGB")
    cover = Image.new("RGB", SIZE, INK)
    print_slice = artwork.crop((0, 0, 1179, 1070))
    print_slice = ImageOps.fit(print_slice, SIZE, Image.Resampling.LANCZOS, centering=(.52, .7))
    print_slice = Image.blend(cover, print_slice, .29)
    mask = Image.new("L", SIZE)
    ImageDraw.Draw(mask).polygon([(0, 0), (1600, 0), (1600, 900), (986, 900), (719, 654), (0, 813)], fill=255)
    cover.paste(print_slice, (0, 0), mask)

    d = ImageDraw.Draw(cover)
    d.line([(0, 817), (720, 658), (984, 900)], fill="#6652b0", width=2)
    d.line([(0, 832), (715, 675), (958, 900)], fill="#4d3d87", width=2)
    d.rectangle((91, 96, 143, 101), fill=LIME)
    d.text((91, 122), "Handshake AI Skills Studio", font=syne(27, 640), anchor="lt", fill=CREAM)
    heading = syne(125, 769)
    assert heading.getlength("Overprint") < 920
    d.text((96, 238), "Overprint", font=heading, anchor="lt", fill="#a14d83")
    d.text((90, 229), "Overprint", font=heading, anchor="lt", fill=LIME)
    d.text((96, 385), "A countdown lock screen", font=syne(44, 660), anchor="lt", fill=CREAM)

    d.line((94, 535, 896, 535), fill="#836dc5", width=2)
    d.text((94, 575), "24 NOV", font=syne(71, 733), anchor="lt", fill=CREAM)
    d.text((511, 594), "13:29 IST", font=syne(41, 686), anchor="lt", fill=CORAL)

    preview = artwork.resize((374, 811), Image.Resampling.LANCZOS)
    d.rectangle((1115, 41, 1498, 857), fill=INK)
    d.line((1112, 40, 1112, 854), fill=LIME, width=3)
    cover.paste(preview, (1120, 43))
    profile = (ART / "source/sRGB.icc").read_bytes()
    cover.save(output, "JPEG", quality=95, subsampling=0, icc_profile=profile)
