"""Render the pressure sheet in daylight and under transmitted light."""
import argparse
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from framing import NATIVE
from printwork import (CLOSE, DAYS, HERE, PLAN, TARGET, Print, bell, close_date, coordinates,
                       local_time, material, pacific_time, pixels, rgb, save, target_time)


DAY_BOUNDS = (54, 438, 310, 564)
NIGHT_BOUNDS = (54, 437, 310, 565)
BOUNDS = {"day": DAY_BOUNDS, "night": NIGHT_BOUNDS}
TABS = ((54, 81), (83, 132), (134, 163), (165, 215))
DAY_INK, DAY_SMALL = "#2d1c23", "#55313a"
NIGHT_INK, NIGHT_SMALL = "#f4e7cd", "#c4cebe"
KEEPER_INK = "#341e22"


def outline(points):
    img = Image.new("L", NATIVE)
    ImageDraw.Draw(img).polygon([pixels(p) for p in points], fill=255)
    return img


def registration_edge(mask, shift, blur):
    moved = Image.new("L", NATIVE)
    moved.paste(mask, pixels(shift))
    return moved.filter(ImageFilter.GaussianBlur(blur))


def tint(image, color, opacity):
    mask = Image.fromarray(np.uint8(np.clip(opacity * 255, 0, 255)))
    image.paste(color, (0, 0, *NATIVE), mask)


def shaded_paper(image, mask, colors, blend, noise):
    dark, lit = map(rgb, colors)
    image.paste(material(dark + blend[..., None] * (lit - dark), noise), (0, 0), mask)


def fray(x0, x1, y, seed):
    rng = Random(seed)
    return [(x, y+rng.uniform(-1.1, .6)) for x in np.linspace(x1, x0, round((x1-x0)/1.7))]


def paper_bed():
    x, y = coordinates()
    wash = bell(x, y, 108, 554, 238, 389)
    rake = bell(x, y, -8, 657, 109, 177)
    base = (rgb("#281f2b") + wash[..., None] * np.array([63, 21, 18])
            + rake[..., None] * np.array([16, 11, 7]))
    image = material(base, .88)
    # The four torn-off lengths leave shallow, raking-light recesses in the bed.
    # Their edges align with the paper shoulders before pulling downhill.
    for i, (a, b) in enumerate(TABS):
        end = (747, 795, 824, 890)[i]
        drag = (35, 40, 45, 57)[i]
        end_y = end - (12+i*4)
        shape = [(a, 520), (b, 520), (b+drag, end_y),
                 *fray(a+drag, b+drag, end_y, 30+i), (a+drag, end), (a+15, 631)]
        mask = outline(shape)
        opacity = np.asarray(mask, dtype=np.float32) / 255
        falloff = .27 + .73 * bell(x, y, 105+i*38, 674, 204, 140+i*19)
        tint(image, "#261c2b", opacity * falloff * .54)
        dark_edge = np.asarray(registration_edge(mask, (-.8, -.3), 1.25), dtype=np.float32)/255
        light_edge = np.asarray(registration_edge(mask, (1.2, 1.2), 1.7), dtype=np.float32)/255
        tint(image, "#d08c70", np.maximum(light_edge-opacity, 0) * falloff * .31)
        tint(image, "#261923", np.maximum(dark_edge-opacity, 0) * falloff * .63)
    return image


def day():
    image = paper_bed()
    x, y = coordinates()
    body = [(54, 438), (300, 438), (310, 448), (310, 521), (54, 521)]
    keeper = [(217, 519), (310, 519), (310, 551), (299, 564), (217, 564)]
    tabs = []
    for i, (a, b) in enumerate(TABS):
        end = (545, 553, 548, 554)[i]
        tabs.append([(a, 519), (b, 519), (b, end-2), *fray(a, b, end, i)])
    silhouette = Image.new("L", NATIVE)
    mask_draw = ImageDraw.Draw(silhouette)
    for shape in [body, keeper, *tabs]:
        mask_draw.polygon([pixels(p) for p in shape], fill=255)
    image.paste("#21131e", (0, 0, *NATIVE), registration_edge(silhouette, (2, 7), 12))
    image.paste("#34222b", (0, 0, *NATIVE), registration_edge(silhouette, (.5, 1), 2))

    light = np.clip(.3 + .7*bell(x, y, 67, 450, 243, 117), 0, 1)
    for tab in tabs:
        shaded_paper(image, outline(tab), ("#c38e73", "#f1cba2"), light, 1.1)
    shaded_paper(image, outline(body), ("#daa983", "#ffe2ba"), light, 1.1)
    shaded_paper(image, outline(keeper), ("#ed795e", "#ffb073"),
                 .25 + .75*bell(x, y, 244, 524, 73, 44), 1.15)
    p = Print(image)
    p.line([(54, 438.3), (299.8, 438.3), (309.7, 448)], "#ffe7c9", .55)
    p.line([(217, 564), (299, 564), (310, 551)], "#be584b", .6)
    p.line([(65, 503.2), (299, 503.2)], "#a77664", .4)
    for tick in range(57, 308, 5):
        p.line([(tick, 520), (tick+1.8, 520)], "#98694f", .6)
    for tick in (54, 82, 133, 164, 216, 310):
        p.dot(tick, 520, 1.5 if 54 < tick < 310 else 2.2, "#55333c")

    p.text(65, 454, "LAST STUB", 10, DAY_SMALL, "mono", group="close")
    p.text(299, 454, "HANDSHAKE CLOSES", 9.6, DAY_SMALL, "mono", "r", group="close")
    p.text(64.2, 485, close_date(), 38, DAY_INK, "serif", group="close")
    p.text(299, 484, local_time(), 23, DAY_INK, "bold", "r", group="close")
    p.text(299, 498.3, pacific_time(), 10, DAY_SMALL, "mono", "r", group="zone")
    p.text(65, 515, "5-DAY WORKBACK", 9.8, DAY_SMALL, "mono", group="workback")
    p.text(299, 515, "NOV / IST", 9.8, DAY_SMALL, "mono", "r", group="workback")

    for i, (a, b) in enumerate(TABS):
        cx = (a+b)/2
        punch(p, cx, 525.2, len(DAYS)-i, "#9f674f", "#f5ce9f")
        day_number = DAYS[i].day
        p.text(cx, 540, str(day_number), 13.3, DAY_INK, "bold", "m", group="milestones")
        if day_number in PLAN:
            p.text(cx, 550, PLAN[day_number], 10.1, DAY_INK, "sans", "m", group="milestones")

    p.text(225, 543, "Submit", 22, KEEPER_INK, "bold", group="target")
    p.text(225, 557, f"{TARGET:%d %b} · {target_time()}", 9.3, KEEPER_INK, "bold", group="target")
    return p


def punch(p, x, y, count, cut, reflection):
    for i in range(count):
        cx = x + (i-(count-1)/2)*3
        p.line([(cx-.5, y+.6), (cx+.45, y-.65)], cut, 1)
        p.line([(cx+.32, y+.85), (cx+1.12, y-.23)], reflection, .35)


def transmitted_bed():
    x, y = coordinates()
    wash = bell(x, y, 320, 573, 203, 378)
    wash += .28 * bell(x, y, 12, 829, 190, 168)
    beam_center = 279 - .48*(y-478)
    beam = np.exp(-((x-beam_center)/(44+.15*np.maximum(0, y-490)))**2)
    beam *= bell(x, y, 156, 630, 272, 207) * np.clip((y-418)/105, 0, 1)
    base = (rgb("#10191a") + wash[..., None] * np.array([6, 19, 19])
            + beam[..., None] * np.array([22, 14, 4]))
    image = material(base, .65, 20)
    # Reverse side. Backlight grazes the spent cuts and passes through one live slot.
    for i, (start, end, length) in enumerate(((65, -100, 827), (103, -65, 853),
                                                (143, -13, 890), (195, 34, 900))):
        shape = [(start-4, 550), (start+8, 550), (end+64, length),
                 *fray(end, end+64, length, 20+i), (start-16, 627)]
        mask = outline(shape)
        cut = np.asarray(mask, dtype=np.float32)/255
        upper_fade = np.clip((y-548)/118, 0, 1)
        tint(image, "#57776c", cut * upper_fade * (.1+.17*beam))
        edge = np.asarray(registration_edge(mask, (1.6, -1), 2.5), dtype=np.float32)/255
        tint(image, "#97a38b", np.maximum(edge-cut, 0) * upper_fade * .23)

    shape = [(265, 502), (291, 501), (247, 682), (120, 909), (86, 913), (196, 660)]
    shaft = outline(shape).filter(ImageFilter.GaussianBlur(35))
    opacity = np.asarray(shaft, dtype=np.float32)/255
    tint(image, "#9d6748", opacity * .34 * bell(x, y, 217, 626, 222, 231))
    return image


def night():
    image = transmitted_bed()
    x, y = coordinates()
    keeper = [(220, 438), (299, 438), (310, 448), (310, 518),
              (303, 524), (285, 524), (281, 529), (220, 529)]
    mask = outline(keeper)
    image.paste("#342c27", (0, 0, *NATIVE), registration_edge(mask, (1, 1), 13))
    shaded_paper(image, mask, ("#2d2420", "#523528"), bell(x, y, 300, 455, 60, 82), .7)
    p = Print(image)
    p.line(keeper[:3], "#ad7350", .8)
    p.line(keeper[2:7], "#cc8d5e", 1)
    p.line(keeper[6:]+keeper[:1], "#735342", .55)
    p.line([(288, 528), (286, 535), (286, 538)], "#b48255", .7)
    p.line([(55, 519), (207, 519)], "#576f63", .6)
    p.line([(55, 535), (207, 535)], "#3b564d", .4)

    p.text(55, 450, "HANDSHAKE CLOSES", 10.2, NIGHT_SMALL, "mono", group="close")
    p.text(54, 499, str(CLOSE.day), 56, NIGHT_INK, "serif", group="close")
    p.text(126, 474.5, CLOSE.strftime("%b"), 24, NIGHT_INK, "serif", group="close")
    p.text(126, 498, local_time(), 19.8, NIGHT_INK, "bold", group="close")
    p.text(55, 514, pacific_time(), 9.4, NIGHT_SMALL, "mono", group="zone")
    p.text(55, 532, "5-DAY WORKBACK · NOV / IST", 9.5, NIGHT_SMALL, "mono", group="workback")

    p.text(228, 452, "LAST STUB", 8.8, "#ffcc96", "mono", group="target")
    p.text(228, 466, "OUR TARGET", 8.8, "#ffcc96", "mono", group="target")
    p.text(227.5, 493, "Submit", 22.5, "#ffdfad", "bold", group="target")
    p.text(228, 509, f"{TARGET:%d %b} · {target_time()}", 9, "#ffe4ba", "bold", group="target")

    for i, (cx, date) in enumerate(zip((62, 105, 144, 188, 286), DAYS)):
        keeper_slot = date == TARGET
        ink = "#fbc990" if keeper_slot else NIGHT_INK
        punch(p, cx, 540, len(DAYS)-i, "#ae8b61" if keeper_slot else "#74958a", "#314f48")
        p.text(cx, 552, f"{date:%d %b}" if keeper_slot else str(date.day), 11.6,
               ink, "bold", "m", group="milestones")
        if date.day in PLAN:
            p.text(cx, 562.5, PLAN[date.day], 9.6, NIGHT_SMALL, align="m", group="milestones")
    return p


RENDERERS = {"day": day, "night": night}


def filename(stock):
    return f"last-stub-phase10-{stock}-iphone.png"


if __name__ == "__main__":
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE / "exports")
    args = parser.parse_args()
    for stock, render in RENDERERS.items():
        save(render().image, args.out / filename(stock))
