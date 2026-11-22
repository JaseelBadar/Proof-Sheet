"""Render the full-screen, hand-authored Bell Lap ribbon and lettering."""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from lettering import letter, measure

HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 1179, 2556
SIZE = (WIDTH, HEIGHT)
FACTOR = 2
ICC = (HERE / "sRGB.icc").read_bytes()

APPEARANCES = {
    "ember": {
        "field": (19, 14, 19),
        "field_light": (31, 15, 13),
        "ambient": (73, 38, 49),
        "metal": (202, 99, 66),
        "lit": (255, 177, 98),
        "rail": (255, 95, 61),
        "finish": (255, 223, 173),
        "ink": (255, 244, 215),
        "secondary": (217, 190, 169),
        "target": (255, 164, 105),
    },
    "ion": {
        "field": (9, 15, 28),
        "field_light": (9, 23, 49),
        "ambient": (27, 72, 101),
        "metal": (37, 122, 222),
        "lit": (92, 192, 250),
        "rail": (85, 201, 255),
        "finish": (219, 255, 144),
        "ink": (234, 248, 255),
        "secondary": (168, 205, 220),
        "target": (221, 255, 133),
    },
}
DARK = (11, 14, 22)
FACE_EDGES = (-.50, -.475, -.465, -.45, -.405, -.34, -.31, -.155, -.08, -.065, -.055,
              .01, .09, .15, .18, .25, .33, .36, .40, .43, .46, .50)
FACE_DEPTHS = (.10, .62, .88, .43, .26, .12, .52, .39, .22, .79, .65,
               .37, .24, .13, .53, .39, .12, .54, .46, .68, .19)
MAIN_EMBER = (
    (-351, -144, 450), (134, 102, 295), (218, 381, 219), (154, 699, 158),
    (119, 1046, 132), (62, 1372, 150), (63, 1597, 193),
    (194, 1817, 246), (475, 1919, 319), (775, 1932, 379),
    (1048, 1865, 427), (1357, 1674, 474),
)
MAIN_ION = (
    (-351, -144, 446), (122, 73, 281), (223, 379, 223), (177, 707, 157),
    (131, 1053, 126), (78, 1343, 140), (63, 1585, 184),
    (177, 1820, 239), (468, 1924, 315), (773, 1946, 369),
    (1028, 1864, 470), (1359, 1690, 513),
)
RETURN_EMBER = (
    (1390, -85, 359), (1050, 91, 260), (935, 418, 208), (940, 775, 137),
    (969, 1108, 141), (1009, 1401, 137), (1056, 1674, 222),
    (971, 1944, 363), (752, 2110, 500), (465, 2315, 590), (213, 2564, 639),
    (125, 2785, 498),
)
RETURN_ION = (
    (1434, -106, 414), (1064, 119, 273), (938, 441, 200), (924, 750, 141),
    (963, 1110, 130), (1021, 1390, 149), (1057, 1661, 206),
    (995, 1932, 347), (798, 2109, 490), (481, 2300, 605), (216, 2557, 648),
    (109, 2800, 478),
)


def blend(a, b, factor):
    return tuple(round(first + (last - first) * factor) for first, last in zip(a, b))


def envelope(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def infield(palette):
    """Quiet clock ground with machined contours limited to the outer field."""
    x = np.arange(WIDTH)[None, :]
    y = np.arange(HEIGHT)[:, None]
    falloff = (np.abs(x - 551) / 638) ** 1.7
    upper = np.exp(-((y - 486) / 690) ** 2) * falloff
    lower = np.exp(-(((y - 2160) / 575) ** 2 + ((x - 710) / 820) ** 2))
    center = np.exp(-(((x - 540) / 560) ** 2 + ((y - 1410) / 562) ** 2))
    falloff_center = np.clip((np.abs(x - 561) - 236) / 333, 0, 1)
    radius = np.sqrt(((x - 589) * 1.08) ** 2 + ((y - 1120) * .42) ** 2)
    etched_contours = np.exp(-(np.mod(radius + 23, 47) / 1.0) ** 2) * falloff_center
    pixels = np.empty((HEIGHT, WIDTH, 3), dtype=np.uint8)
    for channel in range(3):
        plane = palette["field"][channel]
        plane = plane + (13 + palette["field_light"][channel]) * (upper * .28 + lower * .40)
        plane -= center * 4
        plane += etched_contours * (palette["ambient"][channel] * .11 + 1)
        pixels[:, :, channel] = np.clip(np.rint(plane), 0, 255)
    return Image.fromarray(pixels).resize((WIDTH * FACTOR, HEIGHT * FACTOR), Image.Resampling.BICUBIC)


def path_samples(nodes):
    knots = np.array((nodes[0], *nodes, nodes[-1]), dtype=float)
    sampled = []
    for p0, p1, p2, p3 in zip(knots, knots[1:], knots[2:], knots[3:]):
        t = np.linspace(0, 1, 35, endpoint=False)[:, None]
        sampled.extend(.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    route = np.array([*sampled, nodes[-1]])
    along = np.gradient(route[:, :2], axis=0)
    norm = np.stack((-along[:, 1], along[:, 0]), axis=1) / np.linalg.norm(along, axis=1)[:, None]
    return route, norm


def offset(route, normal, across, drop=(0, 0)):
    return route[:, :2] + across * route[:, 2, None] * normal + drop


def coords(points):
    return [tuple(point * FACTOR) for point in points]


def stroke(draw, points, ink, width=1):
    draw.line(coords(np.array(points)), fill=ink, width=max(1, round(width * FACTOR)), joint="curve")


def polygon(draw, points, ink):
    draw.polygon(coords(np.array(points)), fill=ink)


def region(draw, left, right, ink):
    polygon(draw, np.vstack((left, right[::-1])), ink)


def field_contours(draw, primary, secondary, palette):
    for route, norm, side in (*primary, *secondary):
        for step in range(1, 5):
            # These align with the same edge as the thick ribbon.
            pos = offset(route, norm, side * (.54 + step * .055))
            ribbon = blend(palette["field"], palette["ambient"], .32 - step * .035)
            stroke(draw, pos, ribbon, 1.4 if step == 1 else .8)


def ribbon(draw, route, normal, palette, *, secondary=False):
    outside = offset(route, normal, -.5)
    inside = offset(route, normal, .5)
    under = (14, 33) if secondary else (13, 26)
    region(draw, outside + under, inside + under, (8, 10, 17))
    region(draw, outside, outside + under, blend(DARK, palette["metal"], .18))
    region(draw, inside, inside + under, blend(DARK, palette["metal"], .27))

    y = route[:, 1]
    below_copy = envelope(1560, 1980, y)
    cap = 1 - envelope(70, 620, y)
    light = .41 + .64 * below_copy + .33 * cap
    if secondary:
        light *= .87
    # The changing reflection follows the banking and the lower return.
    reflection = np.clip(.63 + .26 * np.cos(y / 292 + normal[:, 0] * 2.1), .24, .93)
    glint = .38 * np.exp(-((y - 2128) / 360) ** 2) + .28 * np.exp(-((y - 250) / 170) ** 2)
    face = [offset(route, normal, fraction) for fraction in FACE_EDGES]
    for pos, depth in enumerate(FACE_DEPTHS):
        outer, inner = face[pos], face[pos + 1]
        for index in range(len(route) - 1):
            strength = float(np.clip(depth * light[index] + .08 * reflection[index], 0, 1))
            tint = min(1, float(reflection[index]) * .30 + float(glint[index]) * depth)
            metal = blend(palette["metal"], palette["lit"], tint)
            region(draw, outer[index:index + 2], inner[index:index + 2], blend(DARK, metal, strength))

    # Longitudinal rail, ledge bevels and fine tooling lines.
    for across, weight, width in ((-.475, .72, 2.1), (-.343, .33, 1.4), (-.095, .29, 1.1),
                                  (.167, .31, 1), (.34, .46, 1.2), (.455, .57, 1.7),
                                  (-.395, .22, .85), (-.387, .16, .8), (.061, .25, .8), (.075, .19, .8)):
        track = offset(route, normal, across)
        for i in range(len(track) - 1):
            highlight = float(weight * light[i])
            stroke(draw, track[i:i + 2], blend(DARK, palette["rail"], highlight), width)

    paint = offset(route, normal, .238)
    for i in range(len(paint) - 1):
        strength = float(.25 + .63 * below_copy[i] + .11 * cap[i])
        stroke(draw, paint[i:i + 2], blend(DARK, palette["rail"], strength), 2.4 + 2.5 * below_copy[i])

    # Precision joints and inset grip blocks repeat along the curved surface.
    for i in range(3, len(route) - 4, 13):
        center, width = route[i, :2], route[i, 2]
        edge = center + normal[i] * width * np.array([[-.435], [-.345]])
        inner = center + normal[i] * width * np.array([[.34], [.427]])
        tint = blend(DARK, palette["lit"], float(.27 + .34 * below_copy[i]))
        stroke(draw, edge, tint, 1.9)
        stroke(draw, inner, blend(DARK, palette["lit"], float(.11 + .23 * below_copy[i])), 1.6)

    for index in (19, 50, 117, 192, 248, 309, 353):
        if index + 5 >= len(route):
            continue
        section = slice(index, index + 5)
        for low, high in ((-.267, -.24), (-.224, -.197), (-.181, -.154)):
            l = offset(route[section], normal[section], low)
            r = offset(route[section], normal[section], high)
            shade = float(.26 + .46 * below_copy[index] + .11 * cap[index])
            region(draw, l, r, blend(DARK, palette["lit"], shade))

    if not secondary:
        return
    # The wake-up screen contains a real transverse finish line on the lower
    # return. Its tiles sit on the same projected banking as the metal faces.
    gate = int(np.argmin(np.abs(y - 2182)))
    divisions = np.linspace(-.456, .454, 10)
    for row, (start, end) in enumerate(zip((gate - 10, gate - 4, gate + 2), (gate - 4, gate + 2, gate + 8))):
        samples = slice(start, end + 1)
        for column, (low, high) in enumerate(zip(divisions, divisions[1:])):
            l = offset(route[samples], normal[samples], low)
            r = offset(route[samples], normal[samples], high)
            tint = palette["finish"] if (row + column) % 2 == 0 else blend(DARK, palette["metal"], .22)
            region(draw, l, r, tint)
    for i in (gate - 13, gate + 11):
        seam = route[i, :2] + normal[i] * route[i, 2] * np.array([[-.48], [.48]])
        stroke(draw, seam, palette["finish"], 1.7)

    # Physical arrowheads cut into a single face after the finish line.
    for i in range(gate + 19, len(route) - 12, 10):
        tangent = route[i + 1, :2] - route[i - 1, :2]
        tangent /= np.linalg.norm(tangent)
        center = route[i, :2] - .12 * route[i, 2] * normal[i]
        side = 19 * normal[i]
        stroke(draw, [center - 18 * tangent + side, center + 7 * tangent, center - 18 * tangent - side],
               blend(DARK, palette["finish"], .68), 3.2)


def gantry(draw, route, normal, palette):
    """Project a raised finish gantry with a dark face and an illuminated edge."""
    i = int(np.argmin(np.abs(route[:, 1] - 2280)))
    center = route[i, :2]
    across = normal[i]
    tangent = route[i + 1, :2] - route[i - 1, :2]
    tangent /= np.linalg.norm(tangent)
    footing = route[i, 2] * .468
    far, near = center + across * footing, center - across * footing
    lift = np.array((-26, -208))
    far_top, near_top = far + lift, near + lift
    height = np.array((0, 28))
    depth = tangent * 34 + (-2, 1)
    warm = palette["metal"]
    inner = blend(DARK, warm, .29)
    specular = blend(palette["lit"], palette["finish"], .42)
    lip = blend(DARK, palette["finish"], .79)

    # Feet align to the checker track. The far support is in shadow.
    for foot, head, shade, weight in ((far, far_top, .31, 10), (near, near_top, .52, 13)):
        skew = tangent * weight
        polygon(draw, [foot - skew * 2.4, foot + skew * 2.5, foot + skew * 2.5 + depth,
                       foot - skew * 2.4 + depth], blend(DARK, warm, .20))
        polygon(draw, [foot - skew, foot + skew, head + skew, head - skew], blend(DARK, warm, shade))
        polygon(draw, [foot + skew, foot + skew + depth * .62,
                       head + skew + depth * .62, head + skew], inner)
        stroke(draw, [foot - skew, head - skew], blend(DARK, palette["lit"], shade + .18), 2.8)

    # Three planes and the light slot share the same physical corners.
    a, b = far_top + across * 22, near_top - across * 28
    polygon(draw, [a, b, b - depth, a - depth], blend(DARK, warm, .71))
    polygon(draw, [b, b + height, b + height - depth, b - depth], blend(DARK, warm, .39))
    polygon(draw, [a, b, b + height, a + height], blend(DARK, warm, .36))
    for t0, t1 in ((.012, .17), (.195, .805), (.83, .986)):
        start, end = a + (b - a) * t0, a + (b - a) * t1
        stroke(draw, [start + (0, 7), end + (0, 7)], specular, 3.5)
        stroke(draw, [start + (0, 13), end + (0, 13)], lip, 1.15)
    for t in np.linspace(.21, .79, 17):
        point = a + (b - a) * t + (0, 21)
        stroke(draw, [point, point - depth * .15], blend(DARK, palette["metal"], .63), 1.8)
    stroke(draw, [a + height, b + height], blend(DARK, warm, .62), 1.9)


def icon(draw, x, y, glyph, ink):
    def lines(points, width=3.15):
        stroke(draw, [(x + px, y + py) for px, py in points], ink, width)

    if glyph == "crop":
        for path in (
            ((0, 11), (0, 0), (11, 0)), ((29, 0), (40, 0), (40, 11)),
            ((0, 29), (0, 40), (11, 40)), ((29, 40), (40, 40), (40, 29)),
        ):
            lines(path)
        lines(((12, 22), (18, 28), (30, 14)), 3.45)
    elif glyph == "link":
        lines(((16, 24), (10, 30), (4, 30), (0, 26), (0, 20), (11, 9), (17, 9), (21, 13)))
        lines(((19, 27), (23, 31), (29, 31), (40, 20), (40, 14), (36, 10), (30, 10), (24, 16)))
        lines(((15, 25), (25, 15)), 3.6)
    else:
        lines(((4, 19), (38, 2), (22, 38), (16, 24), (4, 19), (38, 2)))
        lines(((16, 24), (29, 12)), 3.25)


def programme(image, palette):
    draw = ImageDraw.Draw(image)
    ink, dim, target = (palette[key] for key in ("ink", "secondary", "target"))
    x0, x1 = 230, 874
    accent = palette["rail"]
    stroke(draw, [(x0, 1429), (x0 + 22, 1429)], target, 3.25)
    letter(image, "HANDSHAKE CLOSES", (x0 + 37, 1422), 22, ink, 3.6, FACTOR)
    letter(image, "24", (x0, 1458), 78, ink, 5, FACTOR)
    letter(image, "NOV", (x0 + 133, 1503), 30, ink, 4.1, FACTOR)
    letter(image, "13:29", (x1 - 57, 1460), 72, ink, 5, FACTOR, right=True)
    letter(image, "IST", (x1, 1508), 22, dim, 3.1, FACTOR, right=True)

    # The three workback marks use the same line and cut corners as the track.
    stroke(draw, [(x0, 1565), (x1, 1565)], blend(DARK, accent, .54), 1.5)
    for x, date, label, visual in (
        (x0, "20 NOV", "TEST FIT", "crop"),
        (438, "22 NOV", "VERIFY LINK", "link"),
        (673, "23 NOV", "SUBMIT", "send"),
    ):
        stock = target if visual == "send" else ink
        stroke(draw, [(x, 1565), (x + 12, 1565)], stock, 3.5)
        icon(draw, x + 2, 1590, visual, stock)
        letter(image, date, (x + 57, 1588), 17, dim if visual != "send" else target, 2.8, FACTOR)
        letter(image, label, (x + 57, 1615), 19.5, stock, 3, FACTOR)
    letter(image, "18:00 IST", (721, 1652), 26, target, 3, FACTOR)
    assert 721 + measure("18:00 IST", 26, 3) < 884


def compose(stock, *, lettering=True):
    palette = APPEARANCES[stock]
    image = infield(palette)
    draw = ImageDraw.Draw(image)
    main, returned = ((MAIN_EMBER, RETURN_EMBER) if stock == "ember" else (MAIN_ION, RETURN_ION))
    left, left_normal = path_samples(main)
    right, right_normal = path_samples(returned)
    field_contours(draw, [(left, left_normal, -1)], [(right, right_normal, -1)], palette)
    ribbon(draw, right, right_normal, palette, secondary=True)
    ribbon(draw, left, left_normal, palette)
    gantry(draw, right, right_normal, palette)
    if lettering:
        programme(image, palette)
    return image.resize(SIZE, Image.Resampling.LANCZOS)


def filename(stock):
    return f"bell-lap-{stock}-iphone-15-pro.png"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=HERE.parent / "exports")
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    for stock in APPEARANCES:
        target = args.directory / filename(stock)
        compose(stock).save(target, format="PNG", icc_profile=ICC, compress_level=8)
        print(target)


if __name__ == "__main__":
    main()
