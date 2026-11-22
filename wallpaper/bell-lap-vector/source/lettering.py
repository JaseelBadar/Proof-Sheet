"""Original, polygonal lettering drawn for this wallpaper."""

from PIL import Image, ImageDraw


# Each figure is drafted on a 76-unit cap height with asymmetric corner cuts.
# A second contour, where present, cuts out the counter.
FIGURES = {
    "0": (54, (
        ((10, 0), (49, 0), (54, 6), (54, 65), (43, 76), (5, 76), (0, 70), (0, 11)),
        ((16, 13), (41, 13), (41, 58), (36, 63), (13, 63), (13, 17)),
    )),
    "1": (34, (
        ((21, 0), (34, 0), (34, 76), (20, 76), (20, 18), (0, 25), (0, 12)),
    )),
    "2": (53, (
        ((11, 0), (48, 0), (53, 5), (53, 31), (17, 61), (17, 63), (53, 63),
         (53, 76), (0, 76), (0, 60), (40, 25), (40, 13), (17, 13), (10, 20), (0, 20), (0, 11)),
    )),
    "3": (52, (
        ((10, 0), (47, 0), (52, 5), (52, 29), (43, 37), (52, 44), (52, 65),
         (41, 76), (5, 76), (0, 71), (0, 60), (12, 60), (15, 64), (34, 64), (39, 59),
         (39, 47), (34, 43), (18, 43), (18, 31), (34, 31), (39, 26), (39, 12), (16, 12), (9, 19), (0, 19), (0, 10)),
    )),
    "4": (58, (
        ((30, 0), (45, 0), (45, 49), (58, 49), (58, 61), (45, 61), (45, 76),
         (32, 76), (32, 61), (0, 61), (0, 47)),
        ((32, 19), (13, 49), (32, 49)),
    )),
    "8": (53, (
        ((10, 0), (47, 0), (52, 5), (52, 29), (45, 36), (53, 44), (53, 65), (42, 76),
         (5, 76), (0, 71), (0, 45), (8, 37), (1, 30), (1, 9)),
        ((17, 12), (39, 12), (39, 26), (34, 31), (14, 31), (14, 15)),
        ((18, 43), (35, 43), (40, 48), (40, 59), (35, 64), (13, 64), (13, 48)),
    )),
    "9": (52, (
        ((10, 0), (47, 0), (52, 5), (52, 65), (41, 76), (4, 76), (0, 71),
         (0, 60), (12, 60), (15, 64), (34, 64), (39, 59), (39, 43), (5, 43), (0, 38), (0, 10)),
        ((18, 12), (39, 12), (39, 31), (13, 31), (13, 17)),
    )),
    ":": (13, (
        ((4, 20), (13, 20), (13, 29), (9, 33), (0, 33), (0, 24)),
        ((4, 49), (13, 49), (13, 58), (9, 62), (0, 62), (0, 53)),
    )),
}

# Small capitals use their own strokes rather than scaled-down figure outlines.
# Paths are on an 11-unit cap height and share a precise oblique corner cut.
CAPITALS = {
    "A": (8, (((0, 11), (3, 1), (4, 0), (5, 1), (8, 11)), ((1, 7), (7, 7)))),
    "B": (8, (((0, 11), (0, 0), (6, 0), (8, 2), (8, 4), (6, 5.4), (8, 7), (8, 9), (6, 11), (0, 11)), ((0, 5.4), (6, 5.4)))),
    "C": (8, (((8, 0), (2, 0), (0, 2), (0, 9), (2, 11), (8, 11)),)),
    "D": (8, (((0, 11), (0, 0), (5, 0), (8, 3), (8, 8), (5, 11), (0, 11)),)),
    "E": (8, (((8, 0), (0, 0), (0, 11), (8, 11)), ((0, 5.4), (6, 5.4)))),
    "F": (7, (((7, 0), (0, 0), (0, 11)), ((0, 5.4), (6, 5.4)))),
    "H": (8, (((0, 0), (0, 11)), ((8, 0), (8, 11)), ((0, 5.4), (8, 5.4)))),
    "I": (2, (((1, 0), (1, 11)),)),
    "K": (8, (((0, 0), (0, 11)), ((8, 0), (2, 6), (0, 6)), ((3, 5), (8, 11)))),
    "L": (7, (((0, 0), (0, 11), (7, 11)),)),
    "M": (10, (((0, 11), (0, 0), (2, 0), (5, 6), (8, 0), (10, 0), (10, 11)),)),
    "N": (8, (((0, 11), (0, 0), (1, 0), (7, 11), (8, 11), (8, 0)),)),
    "O": (8, (((2, 0), (7, 0), (8, 1), (8, 9), (6, 11), (1, 11), (0, 10), (0, 2), (2, 0)),)),
    "P": (8, (((0, 11), (0, 0), (6, 0), (8, 2), (8, 4.7), (6, 6.7), (0, 6.7)),)),
    "R": (8, (((0, 11), (0, 0), (6, 0), (8, 2), (8, 4.5), (6, 6.5), (0, 6.5)), ((4.5, 6.5), (8, 11)))),
    "S": (8, (((8, 0), (2, 0), (0, 2), (0, 4), (2, 5.5), (6, 5.5), (8, 7), (8, 9), (6, 11), (0, 11)),)),
    "T": (8, (((0, 0), (8, 0)), ((4, 0), (4, 11)))),
    "U": (8, (((0, 0), (0, 9), (2, 11), (6, 11), (8, 9), (8, 0)),)),
    "V": (8, (((0, 0), (3, 10), (4, 11), (5, 10), (8, 0)),)),
    "Y": (8, (((0, 0), (4, 6), (8, 0)), ((4, 6), (4, 11)))),
}


def measure(text, height, spacing):
    advance = 0
    for glyph in text:
        if glyph == " ":
            advance += height * 0.40 + spacing
        else:
            figures = glyph in FIGURES
            width = (FIGURES if figures else CAPITALS)[glyph][0]
            advance += width * height / (76 if figures else 11) + spacing
    return advance - spacing


def letter(image, text, xy, height, ink, spacing, factor, *, right=False):
    """Set separately authored figures and capitals on a common cap line."""
    draw = ImageDraw.Draw(image)
    x, y = xy
    if right:
        x -= measure(text, height, spacing)
    for glyph in text:
        if glyph == " ":
            x += height * 0.40 + spacing
            continue
        if glyph in FIGURES:
            width, contours = FIGURES[glyph]
            scale = height / 76
            if len(contours) == 1 or glyph == ":":
                for contour in contours:
                    draw.polygon([((x + dx * scale) * factor, (y + dy * scale) * factor)
                                  for dx, dy in contour], fill=ink)
            else:
                # The outline and its counter occupy their own temporary mask.
                left, top = round(x * factor), round(y * factor)
                size = (round(width * scale * factor) + 2, round(height * factor) + 2)
                mask = Image.new("L", size)
                shape = ImageDraw.Draw(mask)
                for index, contour in enumerate(contours):
                    shape.polygon([(dx * scale * factor, dy * scale * factor)
                                   for dx, dy in contour], fill=255 if index == 0 else 0)
                image.paste(ink, (left, top), mask)
        else:
            width, strokes = CAPITALS[glyph]
            scale = height / 11
            thickness = max(1, round(height * 0.135 * factor))
            for path in strokes:
                points = [((x + dx * scale) * factor, (y + dy * scale) * factor) for dx, dy in path]
                draw.line(points, fill=ink, width=thickness, joint="curve")
        x += width * scale + spacing
