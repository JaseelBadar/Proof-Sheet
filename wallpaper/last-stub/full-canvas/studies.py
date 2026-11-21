"""Rebuild the two preliminary art-direction studies for Phase 10."""
from PIL import Image, ImageDraw

from framing import DAY
from printwork import (DAYS, HERE, PLAN, Print, bell, close_date, coordinates, font,
                       local_time, material, pacific_time, rgb, save, target_time)


def pressure():
    x, y = coordinates()
    light = bell(x, y, 108, 635, 225, 370)
    base = rgb("#29202b") + light[..., None] * (rgb("#684343") - rgb("#29202b"))
    p = Print(material(base, .85))
    for i, (a, b) in enumerate(((55, 82), (85, 126), (129, 157), (160, 213))):
        end = 720 + i * 36
        p.polygon([(a, 519), (b, 519), (b+31, end-32), (a+35, end)], "#51323b")
        p.line([(a, 519), (a+35, end), (b+31, end-32)], "#78504b", 1)
        p.line([(a+3, 520), (a+38, end-6)], "#38242e", 1.4)
        end_tab = (541, 552, 544, 552)[i]
        p.polygon([(a, 515), (b, 515), (b, end_tab), (b-6, end_tab+4),
                   (a, end_tab-2)], "#ddba90")
        cx = (a+b)/2
        p.text(cx, 533-i%2*2, str(DAYS[i].day), 12, "#342327", align="m")
        if DAYS[i].day in PLAN:
            p.text(cx, 544, PLAN[DAYS[i].day], 8.5, "#342327", align="m")
    p.polygon([(54, 437), (302, 437), (310, 445), (310, 519), (54, 519)], "#eed3aa")
    p.polygon([(216, 518), (310, 518), (310, 550), (299, 564), (216, 564)], "#f29c64")
    p.text(65, 451, "LAST STUB", 10, "#563137", "mono")
    p.text(298, 451, "OFFICIAL CLOSE", 9, "#563137", "mono", "r")
    p.text(65, 482, close_date(), 37, "#321d25", "serif")
    p.text(298, 480, local_time(), 22, "#321d25", "bold", "r")
    p.text(298, 496, pacific_time(), 10, "#563137", "mono", "r")
    p.text(65, 511, "5-DAY WORKBACK · NOV / IST", 9, "#563137", "mono")
    p.text(226, 538, "Submit", 22, "#3b211d", "bold")
    p.text(226, 554, f"23 Nov · {target_time()}", 9, "#3b211d")
    p.line([(55, 519), (310, 519)], "#83554e")
    return p.image


def exposure():
    x, y = coordinates()
    light = bell(x, y, 303, 543, 170, 193)
    base = rgb("#121a21") + light[..., None] * (rgb("#2c4d4e") - rgb("#121a21"))
    p = Print(material(base, .65))
    # Stacked, diminishing exposures converge on the keeper at the aperture.
    for i, (start, stop) in enumerate(((607, 938), (578, 837), (544, 742), (513, 648), (486, 570))):
        color = ("#263b3b", "#334748", "#425550", "#586356", "#b68f57")[i]
        p.polygon([(-55, stop+29), (397, start+29), (397, start+39-i),
                   (-55, stop+65-i*4)], color)
    p.polygon([(287, 437), (308, 437), (308, 564), (287, 565)], "#b88c51")
    p.polygon([(293, 436), (307, 436), (307, 563), (293, 565)], "#e2b26b")
    p.text(57, 450, "EXPOSURE", 10, "#d6dfd3", "mono")
    p.text(280, 450, "OFFICIAL CLOSE", 9, "#d6dfd3", "mono", "r")
    p.text(55, 481, close_date(), 37, "#f4e6c9", "serif")
    p.text(280, 481, local_time(), 20, "#f4e6c9", "bold", "r")
    p.text(57, 496, pacific_time(), 10, "#d6dfd3", "mono")
    p.text(57, 511, "5-DAY WORKBACK · NOV / IST", 9, "#d6dfd3", "mono")
    for i, day in enumerate(DAYS):
        cx = (65, 99, 142, 190, 250)[i]
        cy = 548 - i * 3
        p.dot(cx, cy+5, 1.5, "#f5d499")
        p.text(cx, cy, str(day.day), 12, "#f3e6cd", "mono", "m")
        if day.day in PLAN:
            p.text(cx, cy+20, PLAN[day.day], 9, "#e7e9d7", align="m")
    p.text(251, 554, "Submit", 18, "#f7d795", "bold", "m")
    p.text(251, 565, target_time(), 8.8, "#f7d795", "mono", "m")
    return p.image


def study_board():
    board = Image.new("RGB", (1296, 1376), "#eee6d9")
    d = ImageDraw.Draw(board)
    d.text((54, 45), "Two ways to spend five days", fill="#302630", font=font("serif", 62))
    d.text((56, 120), "PHASE 10  /  FULL-CANVAS STUDIES", fill="#5c4b52", font=font("mono", 17))
    for left, frame, art, title, detail in (
        (55, DAY, pressure(), "A   Pressure sheet", "Four dates pull away. Pressure leaves their shapes in the bed."),
        (672, DAY, exposure(), "B   Exposure", "A series of narrowing exposures converges on submission."),
    ):
        d.text((left, 177), title, fill="#34262e", font=font("sans", 35))
        d.text((left, 229), detail, fill="#493d42", font=font("ui", 17))
        board.paste(frame.project(art).resize((461, 1000), Image.Resampling.LANCZOS), (left, 270))
    d.text((55, 1310), "Both replay a measured editor crop. The empty upper band is reserved for the system.",
           fill="#493d42", font=font("ui", 19))
    return board


if __name__ == "__main__":
    save(study_board(), HERE / "review/phase10-art-direction-studies.png")
