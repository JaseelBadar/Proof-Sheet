"""Build separate illustrative system overlays and compare the measured editor crops."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from framing import DAY, IDENTITY, NIGHT, NATIVE, STACK_TOP, WIDGET_BOTTOM
from printwork import HERE, font, save
from render import filename


BOARD, INK, MUTED = "#ece4d8", "#30252d", "#685459"
WHITE = "#f2eaf0"


def mark(draw, at, text, size, color=INK, face="sans", anchor="la"):
    draw.text(at, text, fill=color, font=font(face, size), anchor=anchor)


def system_overlay(stock, stack):
    """Illustrative screen furniture in screenshot pixels, outside the artwork."""
    overlay = Image.new("RGBA", NATIVE)
    d = ImageDraw.Draw(overlay)
    d.rounded_rectangle((415, 27, 764, 109), radius=40, fill="#09090b")
    mark(d, (589, 202), "Sat 21 Nov", 65, WHITE, "ui", "mt")
    mark(d, (589, 341), "8:32" if stock == "day" else "8:33", 326, WHITE, "light", "mt")
    d.arc((367, 739, 464, 836), -90, 233, fill=WHITE, width=7)
    mark(d, (416, 774), "86", 32, WHITE, "ui", "mt")
    d.line((518, 756, 518, 830), fill=(242, 234, 240, 74), width=2)
    mark(d, (551, 747), "18°", 50, WHITE, "ui", "lt")
    mark(d, (552, 807), "Weather", 28, WHITE, "ui", "lt")
    d.rounded_rectangle((727, 761, 785, 820), radius=8, outline=WHITE, width=5)
    d.line((729, 777, 782, 777), fill=WHITE, width=4)

    if stack:
        surface = (72, 49, 57, 240) if stock == "day" else (33, 52, 48, 240)
        for inset, offset in ((46, 83), (26, 43), (0, 0)):
            d.rounded_rectangle((48+inset, STACK_TOP+offset, 1131-inset, STACK_TOP+188+offset),
                                radius=43, fill=surface, outline=(255, 255, 255, 82), width=2)
        d.rounded_rectangle((86, STACK_TOP+47, 163, STACK_TOP+124), radius=18,
                            outline=WHITE, width=4)
        d.line((94, STACK_TOP+68, 153, STACK_TOP+68), fill=WHITE, width=4)
        mark(d, (191, STACK_TOP+42), "Calendar", 31, WHITE, "ui")
        mark(d, (191, STACK_TOP+88), "Final review", 38, WHITE)
    for cx in (224, 954):
        d.ellipse((cx-83, 2230, cx+83, 2396), fill=(39, 36, 44, 175),
                  outline=(255, 255, 255, 100), width=4)
    d.polygon([(204, 2300), (244, 2300), (235, 2323), (235, 2352),
               (213, 2352), (213, 2323)], fill=WHITE)
    d.line((204, 2288, 244, 2288), fill=WHITE, width=6)
    d.rounded_rectangle((914, 2296, 995, 2346), radius=9, outline=WHITE, width=6)
    d.ellipse((942, 2309, 968, 2335), outline=WHITE, width=4)
    d.line((939, 2287, 969, 2287), fill=WHITE, width=5)
    d.rounded_rectangle((390, 2485, 789, 2498), radius=6, fill=WHITE)
    return overlay


def lock_screen(art, frame, stock, stack):
    return Image.alpha_composite(frame.project(art).convert("RGBA"),
                                 system_overlay(stock, stack)).convert("RGB")


def open_rgb(path):
    with Image.open(path) as original:
        return original.convert("RGB")


def crop_board(exports):
    board = Image.new("RGB", (1500, 1066), BOARD)
    d = ImageDraw.Draw(board)
    mark(d, (48, 25), "Last Stub on the lock screen", 55, face="serif")
    mark(d, (50, 106), "PHASE 10  /  iPHONE 15 PRO FIT SIMULATION", 17, MUTED, "mono")
    day, night = (open_rgb(exports / filename(stock)) for stock in ("day", "night"))
    panels = [
        ("Day master", "Clean PNG", day),
        ("Day · widgets + stack", "Phase 09 Day crop replay", lock_screen(day, DAY, "day", True)),
        ("Night · widgets", "Phase 09 Night crop replay", lock_screen(night, NIGHT, "night", False)),
        ("Night · widgets + stack", "Unzoomed comparison", lock_screen(night, IDENTITY, "night", True)),
    ]
    for i, (title, subtitle, frame) in enumerate(panels):
        x = 48 + i * 363
        mark(d, (x, 146), title, 23)
        mark(d, (x, 179), subtitle, 16, MUTED, "mono")
        phone = frame.resize((315, 683), Image.Resampling.LANCZOS)
        mask = Image.new("L", phone.size)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 314, 682), radius=34, fill=255)
        board.paste(phone, (x, 221), mask)
    mark(d, (48, 945), "The overlays model a large clock, one widget row, and a collapsed notification stack.", 22)
    mark(d, (48, 982), "The captures measured the crop and editor slot. Notification height and installed fit still need a phone test.",
         19, MUTED, "ui")
    return board


def comparison(exports, captures):
    board = Image.new("RGB", (1600, 730), BOARD)
    d = ImageDraw.Draw(board)
    mark(d, (49, 23), "Where the Phase 09 ticket landed", 55, face="serif")
    mark(d, (51, 100), "SAME SCREEN WINDOW  /  ROWS 605–1805 OF A 1179 × 2556 CAPTURE", 16, MUTED, "mono")
    for i, (stock, frame, capture) in enumerate(zip(("day", "night"), (DAY, NIGHT), captures)):
        old = open_rgb(capture)
        if old.size != NATIVE:
            raise ValueError(f"Expected a native iPhone 15 Pro capture: {capture}")
        new = frame.project(open_rgb(exports / filename(stock)))
        # Replay the reserved height of the editor slot, without assigning its
        # placeholder or resize handles to the installed lock screen.
        layer = Image.new("RGBA", NATIVE)
        ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle((55, 671, 1124, WIDGET_BOTTOM-4), radius=50,
                             outline=(246, 235, 241, 148), width=4)
        mark(ld, (589, 779), "Reserved widget region", 42, "#ded5dc", "ui", "mt")
        new = Image.alpha_composite(new.convert("RGBA"), layer).convert("RGB")
        for j, (case, art) in enumerate((("09 · editor capture", old), ("10 · crop replay", new))):
            x = 50 + i * 785 + j * 372
            mark(d, (x, 147), f"{stock.title()}  /  {case}", 22)
            board.paste(art.crop((0, 605, 1179, 1805)).resize((350, 356), Image.Resampling.LANCZOS), (x, 188))
    mark(d, (51, 579), "The Day ticket reaches past the right edge. The Night ticket meets the right edge.", 22)
    mark(d, (51, 618), "Both new layouts move the date and masthead below the observed widget slot.", 22)
    mark(d, (51, 665), "Phase 10 panels are projected artwork with a marked region. Installed captures are pending.",
         18, MUTED, "ui")
    return board


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", type=Path, nargs=2, metavar=("DAY", "NIGHT"))
    parser.add_argument("--exports", type=Path, default=HERE / "exports")
    parser.add_argument("--out", type=Path, default=HERE / "review")
    args = parser.parse_args()
    save(crop_board(args.exports), args.out / "phase10-fit-simulations.png")
    if args.captures:
        save(comparison(args.exports, args.captures), args.out / "phase09-vs-phase10.png")
