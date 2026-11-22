"""Render the original faceted optical relief with a procedural surface shader."""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

SIZE = (1179, 2556)


def ramp(low, high, value):
    scale = np.clip((value - low) / (high - low), 0, 1)
    return scale * scale * (3 - 2 * scale)


def exp_square(value):
    return np.exp(-value * value)


def specular(height, light, sharpness, width):
    dy, dx = np.gradient(height)
    nx, ny = -dx * width, -dy * width
    inv = 1 / np.sqrt(nx * nx + ny * ny + 1)
    nx, ny = nx * inv, ny * inv
    rx, ry, rz = 2 * nx * inv, 2 * ny * inv, 2 * inv * inv - 1
    alignment = rx * light[0] + ry * light[1] + rz * light[2]
    return np.clip(alignment, 0, 1) ** sharpness


def add(surface, color, amount):
    surface += amount[:, :, None] * np.array(color, dtype="float32")


def substrate(x, y, width):
    # Two directional passes ground the ruling into the metal.
    line = x - .31 * y + .10 * np.sin(y * 2.80 + .92 * x)
    cross = .64 * x + .87 * y + .12 * np.sin((x - .45 * y) * 3.05)
    flank = ramp(.19, .85, np.abs(x))
    bright_zone = 1 - exp_square((y - .27) / .52)
    fine = .5 + .5 * np.cos(254 * line + .24 * np.sin(11 * y))
    longer = .5 + .5 * np.sin(26.5 * cross)
    left = exp_square((line + .72) / .11)
    right = exp_square((line - .63) / .26)
    shadow = exp_square((line - .79) / .027)
    pleat = .040 * np.tanh((line + .75) / .08) - .038 * np.tanh((line - .74) / .12)
    height = pleat + (.00035 + flank * .0012) * np.cos(168 * line)
    gloss = specular(height, (-.27, .24, .93), 28, width)

    image = np.full((*line.shape, 3), (.0039, .0047, .0089), dtype="float32")
    add(image, (.021, .026, .048), (.37 * flank + .37 * right + .33 * left) * bright_zone)
    add(image, (.013, .019, .040), .38 * (fine ** 3) * flank * bright_zone)
    add(image, (.068, .041, .074), gloss * exp_square((y + 1.1) / .46) * (.15 + .60 * flank))
    add(image, (.013, .022, .047), (longer ** 9) * right * bright_zone * .32)
    add(image, (.039, .050, .094), left * exp_square((y + 1.31) / .47) * (.44 + .46 * fine))
    image *= (1 - .49 * shadow * bright_zone)[:, :, None]

    # A shallow canted fold catches a different softbox on the right.
    turn = .43 + .16 * np.sin(1.68 * y + .39) + .10 * y
    falloff = exp_square((y + .86) / .78)
    bevel = exp_square((x - turn) / .028)
    broad = ramp(turn - .15, turn -.047, x) * (1 - ramp(turn + .044, turn + .15, x))
    add(image, (.032, .044, .110), falloff * (.38 * broad + .62 * bevel))
    add(image, (.082, .037, .072), falloff * exp_square((x - turn + .029) / .013) * .78)
    add(image, (.012, .036, .078), falloff * broad * (.30 + .70 * fine ** 2))
    return image


def convex_distance(x, y, points):
    """Signed edge distance in the projected plane of a convex facet."""
    distance = np.full(x.shape, np.inf, dtype="float32")
    for (x0, y0), (x1, y1) in zip(points, (*points[1:], points[0])):
        dx, dy = x1 - x0, y1 - y0
        distance = np.minimum(distance, (dx * (y - y0) - dy * (x - x0)) / np.hypot(dx, dy))
    return distance


def beam_splitter(face, u, v, spectrum):
    # An offset solid, with unequal bevel shoulders and a translucent face.
    outline = ((-.426, -.055), (-.218, -.280), (.223, -.235), (.453, -.060),
               (.293, .173), (-.160, .243), (-.389, .138))
    face_top = tuple((x * .79 - .022, y * .71 - .038) for x, y in outline)
    edge = convex_distance(u, v, outline)
    shade = exp_square(np.minimum(edge, 0) / .039) * .69
    face *= (1 - shade[:, :, None])
    facet_colors = (
        (.29, .20, .27), (.42, .31, .36), (.38, .52, .53), (.126, .18, .25),
        (.096, .082, .195), (.095, .104, .22), (.23, .18, .27),
    )
    for i, tint in enumerate(facet_colors):
        j = (i + 1) % len(outline)
        points = (outline[i], outline[j], face_top[j], face_top[i])
        local = ramp(-.0008, .0022, convex_distance(u, v, points))
        angles = np.sin((.27 * u + .94 * v) * 37 + i * .34)
        glint = .49 + .47 * (angles + 1) / 2
        face *= (1 - local[:, :, None])
        add(face, tint, glint * local)

    top_edge = convex_distance(u, v, face_top)
    top = ramp(-.001, .0026, top_edge)
    refracted_u = u * .61 + v * 1.18 + .112 * np.sin(4 * u + 1.8)
    refracted = 1 - exp_square((refracted_u + .04) / .185)
    chromatic_line = exp_square((refracted_u - .037) / .020)
    surface = np.full((*u.shape, 3), (.043, .062, .140), dtype="float32")
    add(surface, (.24, .31, .45), refracted * (.24 + .65 * exp_square((u + .10) / .32)))
    add(surface, (.46, .53, .62), chromatic_line * .60)
    add(surface, (.55, .22, .42), exp_square((refracted_u - .013) / .016) * .57)
    add(surface, (.21, .61, .57), exp_square((refracted_u - .068) / .021) * .46)
    add(surface, (.35, .36, .62), exp_square(top_edge / .008) * .66)
    surface += spectrum * (.035 * (.50 + .50 * exp_square((v - .058) / .18)))[:, :, None]
    return face * (1 - top[:, :, None]) + surface * top[:, :, None]


def optical_surface(x, y, width):
    u, v = x - .35, (y - 1.16) * .84
    u, v = .972 * u + .236 * v, -.236 * u + .972 * v
    radial = np.sqrt((u / 1.02) ** 2 + (v / .660) ** 2)
    angle = np.arctan2(v / .660, u / 1.02)
    r = radial + .010 * np.sin(3 * angle + .55) + .008 * np.sin(7 * angle)
    aperture = ((5 * (angle + .77 * (1 - r) + .69 * (1 - r) ** 2)) / (2 * np.pi)) % 1
    vane = r < .995
    mask = 1 - ramp(1.095, 1.118, r)

    # The five vanes have a steep edge, a broad plane and a rounded inner lip.
    bevel_a = ramp(.018, .085, aperture)
    bevel_b = ramp(.77, .995, aperture)
    slope = .12 * bevel_a + .23 * aperture - .23 * bevel_b
    lip = exp_square((aperture - .086) / .044)
    underside = exp_square((aperture - .985) / .045)
    height = (.08 + .14 * r + slope * (ramp(.12, .46, r))) * vane
    height += .064 * exp_square((r - 1.025) / .028)
    height += .010 * exp_square((r - 1.094) / .010)

    hot = specular(height, (-.28, -.37, .887), 28, width)
    cool = specular(height, (.40, -.26, .879), 19, width)
    edge = specular(height, (.65, .44, .619), 22, width)
    long_strip = exp_square((u * .70 - v * .89 - .04) / .19)
    silver = exp_square((u * .85 + v * .45 + .26) / .48)
    shoulder = ramp(.21, .63, r)
    highlights = .26 + .74 * ramp(.34, 1, r)
    abrasion = .5 + .5 * np.cos(428 * r + .61 * np.sin(31 * angle))
    bands = np.sin(28 * r + 12 * aperture + 2.14 * angle)
    spectrum = np.dstack([.66 + .34 * np.cos(1.9 + 2.25 * bands),
                          .62 + .38 * np.cos(3.9 + 2.25 * bands),
                          .72 + .28 * np.cos(5.6 + 2.25 * bands)]).astype("float32")
    face = np.full((*r.shape, 3), (.014, .021, .050), dtype="float32")
    add(face, (.117, .093, .330), (.56 + .44 * silver) * highlights * vane)
    add(face, (.21, .34, .59), cool * (.26 + .60 * silver) * (.18 + .82 * shoulder))
    add(face, (.74, .49, .59), hot * (.22 + .78 * long_strip) * (.32 + .68 * highlights))
    add(face, (.24, .64, .71), edge * highlights)
    add(face, (.47, .46, .79), lip * (.16 + .26 * cool) * shoulder * vane)
    add(face, (.074, .127, .181), (abrasion ** 5) * (.24 + .70 * cool) * highlights * vane)
    face += .092 * spectrum * (shoulder * vane * long_strip)[:, :, None]
    face *= (1 - .64 * underside * shoulder * vane)[:, :, None]
    add(face, (.62, .66, .84), exp_square((r - 1.052) / .017) * (.25 + .62 * exp_square((angle + 1.78) / .69)))
    add(face, (.30, .61, .65), exp_square((r - 1.034) / .004) * (.32 + .63 * cool))
    add(face, (.46, .25, .40), exp_square((r - 1.085) / .007) * (.17 + .56 * hot))
    add(face, (.34, .30, .47), exp_square((r - .94) / .012) * .34 * hot)

    return beam_splitter(face, u, v, spectrum), mask, r


def render(size=SIZE):
    width, height = size
    scale = width / SIZE[0]
    x = (np.arange(width, dtype="float32")[None, :] - width * .50) / (712 * scale)
    y = (np.arange(height, dtype="float32")[:, None] - height * .50) / (712 * scale)
    pixels = substrate(x, y, 712 * scale)
    relief, coverage, radius = optical_surface(x, y, 712 * scale)
    edge_shadow = .68 * exp_square((radius - 1.13) / .047)
    pixels *= (1 - edge_shadow[:, :, None])
    deflected = exp_square((y - (.385 + .056 * x)) / .28)
    lower_fold = exp_square((y - (1.295 + .036 * x)) / .133)
    main_shadow = .87 * deflected * (1 - ramp(.48, .78, np.abs(x)))
    lower_shadow = .92 * lower_fold
    optical_shadow = 1 - np.maximum(main_shadow, lower_shadow)
    pixels = pixels * (1 - coverage[:, :, None]) + relief * (coverage * optical_shadow)[:, :, None]
    fringe = exp_square((radius - 1.26) / .041) + .41 * exp_square((radius - 1.39) / .055)
    add(pixels, (.013, .023, .063), fringe * (1 - .65 * deflected))
    display = np.clip(pixels, 0, 1)
    display = np.where(display <= .0031308, display * 12.92, 1.055 * display ** (1 / 2.4) - .055)
    return Image.fromarray(np.rint(display * 255).astype(np.uint8))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--draft", action="store_true")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    render((393, 852) if args.draft else SIZE).save(args.output, compress_level=5)
