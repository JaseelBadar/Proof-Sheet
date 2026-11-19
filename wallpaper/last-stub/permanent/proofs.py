"""Build review boards using the measured Phase 07 editor framing."""
from pathlib import Path

from PIL import Image, ImageDraw

from render import HERE, PALETTES, filename, font, profile


CAPTURE = HERE.parents[2] / "design/references/Phase_07_iPhone_15_Pro_editor.png"
FRAME = (944, 2048)
# Map 393-wide source units to capture pixels. Endpoints of the upper ink
# rule are x39/354 in the plate and about x103/935 in the photograph editor.
K = (935-103) / (354-39)
TX, TY = 103-39*K, 508-250*K
WIDGET_BOTTOM = 751
MODEL_STACK_TOP = 1410
BOARD, INK, GRAY = "#F2F0E9", "#1C2937", "#41515E"


def label(draw, x, y, value, size, color=INK, face="ui", anchor="lt"):
    draw.text((x, y), value, font=font(face, size), fill=color, anchor=anchor)


def project(image):
    # PIL's affine coefficients map output pixels back to native PNG pixels.
    return image.transform(FRAME, Image.Transform.AFFINE,
                           (3/K, 0, -TX*3/K, 0, 3/K, -TY*3/K),
                           Image.Resampling.BICUBIC)


def system_model(art, stock):
    image = project(art)
    d = ImageDraw.Draw(image)
    ui = "#F3EEE4"
    surface = "#354D85" if stock == "day" else "#283448"
    d.rounded_rectangle((350, 28, 594, 94), radius=33, fill="#080C13")
    label(d, 472, 163, "Thu 19 Nov", 49, ui, anchor="mt")
    label(d, 472, 261, "2:35", 286, ui, "light", "mt")
    d.arc((257, 578, 340, 661), -90, 233, fill=ui, width=6)
    label(d, 299, 603, "86", 29, ui, anchor="mt")
    label(d, 382, 574, "18°", 53, ui)
    label(d, 387, 634, "Weather", 29, ui)
    # The supplied editor capture contains no notifications. This stack is
    # deliberately illustrative. Its placement never enters the fit calibration.
    for inset, offset in [(24, 45), (12, 24), (0, 0)]:
        d.rounded_rectangle((65+inset, MODEL_STACK_TOP+offset, 879-inset, 1538+offset),
                            radius=33, fill=surface, outline="#79879F", width=2)
    d.rounded_rectangle((97, 1443, 157, 1503), radius=14, outline=ui, width=3)
    d.line((107, 1464, 147, 1464), fill=ui, width=3)
    label(d, 177, 1440, "Calendar", 27, ui)
    label(d, 177, 1478, "Focus session", 31, ui)
    for cx in (176, 768):
        d.ellipse((cx-60, 1798, cx+60, 1918), fill=surface, outline="#8792A6", width=2)
    d.polygon([(156,1844),(196,1844),(186,1861),(186,1880),
               (166,1880),(166,1861)], fill=ui)
    d.line((157,1835,195,1835), fill=ui, width=5)
    d.rounded_rectangle((739,1842,797,1878), radius=7, outline=ui, width=4)
    d.ellipse((759,1850,777,1868), outline=ui, width=3)
    d.line((753,1837,778,1837), fill=ui, width=5)
    d.rounded_rectangle((320, 1997, 624, 2007), radius=5, fill=ui)
    return image


def simulations(exports):
    board = Image.new("RGB", (958, 1136), BOARD)
    d = ImageDraw.Draw(board)
    label(d, 43, 28, "Last Stub", 58, face="display")
    label(d, 915, 53, "iPHONE 15 PRO  /  FIT SIMULATIONS", 18, GRAY, "mono", "rt")
    d.line((43, 98, 915, 98), fill=GRAY)
    for x, stock in [(43, "day"), (506, "night")]:
        label(d, x, 117, stock.title(), 29, face="display")
        with Image.open(exports / filename(stock)) as clean:
            phone = system_model(clean, stock).resize((409, 887), Image.Resampling.LANCZOS)
        mask = Image.new("L", phone.size)
        ImageDraw.Draw(mask).rounded_rectangle((0,0,408,886), radius=42, fill=255)
        board.paste(phone, (x, 160), mask)
    label(d, 43, 1069, "Both screens replay the crop estimated from the November 19 editor capture.", 19)
    label(d, 43, 1098, "System elements and notification placement are illustrative. Hardware review is pending.", 18, GRAY)
    return board


def comparison(exports):
    board = Image.new("RGB", (1440, 1010), BOARD)
    d = ImageDraw.Draw(board)
    label(d, 45, 27, "The ticket at default import", 60, face="display")
    label(d, 1395, 50, "LAST STUB  /  FIT REVIEW", 21, GRAY, "mono", "rt")
    d.line((45, 106, 1395, 106), fill=GRAY)
    frames = []
    with Image.open(CAPTURE) as original:
        frames.append(original.convert("RGB"))
    with Image.open(exports / filename("day")) as candidate:
        replay = project(candidate)
    # Draw the editor's empty slot in the same location on the candidate.
    # The source photograph remains a separate, visibly identified panel.
    overlay = ImageDraw.Draw(replay)
    overlay.rounded_rectangle((44, 537, 901, WIDGET_BOTTOM-3), radius=38,
                              outline="#A0B1CF", width=5)
    label(overlay, 472, 626, "+ ADD WIDGETS", 36, "#E0E7F0", anchor="mt")
    frames.append(replay)
    panels = [
        ("07   DEVICE CAPTURE", "Original iPhone editor", "The empty widget slot crosses the numeral.",
         "The right end of the paper continues beyond the screen."),
        ("09   SIMULATED CROP", "Permanent Day candidate", "The five dated counterfoils sit below the modeled slot.",
         "The real import and notification stack still need review."),
    ]
    for x, frame, (tag, title, body, note) in zip((45, 740), frames, panels):
        label(d, x, 129, tag, 19, GRAY, "mono")
        label(d, x, 162, title, 41, face="display")
        # Identical screen window and scale in both panels.
        sample = frame.crop((0, 475, 944, 1375)).resize((655, 625), Image.Resampling.LANCZOS)
        board.paste(sample, (x, 225))
        label(d, x, 871, body, 21)
        label(d, x, 909, note, 20, GRAY)
    d.line((45, 955, 1395, 955), fill=GRAY)
    label(d, 45, 974, "Matched detail from rows 475–1375 of the 944 × 2048 editor frame.", 17, GRAY, "mono")
    return board


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exports", type=Path, default=HERE / "exports")
    parser.add_argument("--out", type=Path, default=HERE / "review")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name, make in [("fit-simulations", simulations), ("phase07-vs-phase09", comparison)]:
        make(args.exports).save(args.out / f"{name}.png", icc_profile=profile(), compress_level=9)
