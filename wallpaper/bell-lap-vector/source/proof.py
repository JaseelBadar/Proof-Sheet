"""Generate labeled proofs. System interface fixtures appear only here."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from render import APPEARANCES, HEIGHT, HERE, SIZE, WIDTH, filename

PHASE10 = {
    "ember": (1.4325771114358932, -203.9240060854121, -1042.6222999274976),
    "ion": (1.4327823177084529, -169.67158224559944, -1042.9009497850736),
}
FRAMES = (
    (1, 0, 0), (1.09964, 0, -190), (1.27371, -102.25, -635.36),
    (1.25366, -84.35, -586.37), *PHASE10.values(),
)


def project(image, transform):
    s, tx, ty = transform
    return image.transform(SIZE, Image.Transform.AFFINE, (1 / s, 0, -tx / s, 0, 1 / s, -ty / s),
                           Image.Resampling.BICUBIC)


def fixtures(image, font, stack):
    """Illustrative date, clock, widgets, shortcuts and notification bounds."""
    overlays = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(overlays)
    white = (244, 245, 240, 244)
    d.rounded_rectangle((417, 29, 762, 108), 40, fill=(2, 4, 9, 255))
    d.text((589, 239), "Sat 21 Nov", anchor="mm", fill=white, font=font(56))
    d.text((589, 468), "10:24", anchor="mm", fill=(242, 244, 255, 222), font=font(265, light=True))
    d.arc((265, 762, 353, 850), -90, 205, fill=white, width=6)
    d.text((309, 802), "86", anchor="mm", font=font(32), fill=white)
    d.text((400, 757), "24°", anchor="lt", font=font(52), fill=white)
    d.text((403, 821), "WEATHER", anchor="lt", font=font(22), fill=white)
    d.line((621, 763, 621, 849), fill=(242, 244, 255, 114), width=2)
    d.text((667, 765), "SAT", anchor="lt", font=font(25), fill=white)
    d.text((666, 804), "21", anchor="lt", font=font(43), fill=white)
    if stack:
        for inset, top in ((66, 1810), (36, 1775), (0, 1740)):
            d.rounded_rectangle((43 + inset, top, 1136 - inset, top + 194), 45, fill=(33, 37, 44, 241),
                                outline=(241, 244, 250, 81), width=2)
        d.rounded_rectangle((92, 1799, 173, 1880), 21, fill=(235, 240, 246, 250))
        d.text((132, 1839), "22", anchor="mm", font=font(33), fill=(22, 31, 50, 255))
        d.text((203, 1802), "Calendar", anchor="lt", font=font(37), fill=white)
        d.text((203, 1859), "Upcoming reminder", anchor="lt", font=font(33), fill=(221, 226, 236, 228))
    for x in (224, 954):
        d.ellipse((x - 76, 2241, x + 76, 2393), fill=(19, 23, 23, 174), outline=(238, 238, 227, 112), width=2)
    d.polygon([(203, 2298), (245, 2298), (237, 2320), (235, 2347), (214, 2347), (212, 2320)], fill=white)
    d.line((204, 2288, 244, 2288), fill=white, width=5)
    d.rounded_rectangle((918, 2299, 988, 2344), 8, outline=white, width=6)
    d.ellipse((943, 2309, 964, 2331), outline=white, width=4)
    d.line((936, 2290, 967, 2290), fill=white, width=5)
    d.rounded_rectangle((404, 2495, 775, 2505), 5, fill=white)
    return Image.alpha_composite(image.convert("RGBA"), overlays).convert("RGB")


def make_proofs(fonts, output):
    def ui_font(size, light=False, bold=False):
        file = "OpenSans-Light.ttf" if light else "OpenSans-Semibold.ttf" if bold else "OpenSans-Regular.ttf"
        return ImageFont.truetype(str(fonts / file), size)

    dark, white, secondary = "#11151e", "#f5f4ef", "#b4bac8"
    device = Image.new("RGB", (1680, 1064), dark)
    labels = ImageDraw.Draw(device)
    labels.text((33, 24), "Bell Lap on iPhone 15 Pro", font=ui_font(47, bold=True), fill=white)
    labels.text((35, 88), "SIMULATION  /  MEASURED PHASE 10 CROP REPLAY  /  APPROX. 143% ZOOM",
                font=ui_font(22), fill=secondary)
    clean = Image.new("RGB", (834, 940), dark)
    clean_labels = ImageDraw.Draw(clean)
    for stock_index, stock in enumerate(APPEARANCES):
        with Image.open(HERE.parent / "exports" / filename(stock)) as file:
            art = file.convert("RGB")
        cx = 16 + stock_index * 409
        clean_labels.text((cx, 12), stock.title(), font=ui_font(24, bold=True), fill=white)
        clean.paste(art.resize((393, 852), Image.Resampling.LANCZOS), (cx, 60))
        projected = project(art, PHASE10[stock])
        for fixture_index, stack in enumerate((False, True)):
            x = 33 + (stock_index * 2 + fixture_index) * 410
            simulated = fixtures(projected, ui_font, stack)
            device.paste(simulated.resize((393, 852), Image.Resampling.LANCZOS), (x, 137))
            subtitle = "Collapsed notifications" if stack else "Clear lock screen"
            labels.text((x, 1010), f"{stock.title()}  /  {subtitle}", font=ui_font(23, bold=True), fill=white)

    device.save(output / "bell-lap-iphone-simulation.jpg", quality=94, subsampling=0)
    clean.save(output / "bell-lap-full-canvas.jpg", quality=95, subsampling=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fonts", type=Path, help="existing Proof Sheet wallpaper/source/assets/preview-fonts")
    parser.add_argument("--output", type=Path, default=HERE.parent / "review")
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    make_proofs(args.fonts, args.output)
