"""Verify the native export and model fit against the registered iPhone crops."""

from datetime import datetime, timedelta, timezone
import hashlib
from io import BytesIO
from itertools import product
import json

import numpy as np
from PIL import Image, ImageChops, ImageColor

from artwork import artwork
from compose import ACID, CORAL, CYAN, FILE, HERE, ICC, PAPER, ROOT, SIZE
from compose import close_layer, composed, print_texture, workback_layer

FRAMES = (
    (1, 0, 0), (1.09964, 0, -190), (1.27371, -102.25, -635.36), (1.25366, -84.35, -586.37),
    (1.4325771114358932, -203.9240060854121, -1042.6222999274976),
    (1.4327823177084529, -169.67158224559944, -1042.9009497850736),
)


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_manifest():
    entries = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for line in entries:
        expected, name = line.split("  ", 1)
        require(digest(ROOT / name) == expected, f"SHA-256 mismatch: {name}")
    return len(entries)


def luminance(samples):
    srgb = samples / 255.0
    linear = np.where(srgb <= .04045, srgb / 12.92, ((srgb + .055) / 1.055) ** 2.4)
    return linear @ (.2126, .7152, .0722)


def project(x, y, frame, zoom, dx, dy):
    scale, tx, ty = frame
    return ((scale * x + tx - SIZE[0] / 2) * zoom + SIZE[0] / 2 + dx,
            (scale * y + ty - SIZE[1] / 2) * zoom + SIZE[1] / 2 + dy)


def check_fit(deadline, workback):
    y, x = np.where(np.asarray(deadline)[:, :, 3] >= 40)
    x_span, y_span = np.array((x.min(), x.max() + 1)), np.array((y.min(), y.max() + 1))
    foot_y, foot_x = np.where(np.asarray(workback)[:, :, 3] >= 40)
    main, foot = np.full(4, np.inf), np.full(2, np.inf)
    for frame, zoom, dx, dy in product(FRAMES, (.98, 1, 1.02), (-15, 0, 15), (-18, 0, 18)):
        sx, sy = project(x_span, y_span, frame, zoom, dx, dy)
        ax, ay = project(foot_x, foot_y, frame, zoom, dx, dy)
        main = np.minimum(main, (sx[0], SIZE[0] - sx[1], sy[0] - 938, 1740 - sy[1]))
        shortcuts = min(np.min(np.hypot(ax - center, ay - 2317) - 76) for center in (224, 954))
        foot = np.minimum(foot, (ay.min() - 2004, shortcuts))
        require(ax.min() > 48 and ax.max() < SIZE[0] - 48, "Workback side clip")
    require(np.all(main >= (48, 48, 24, 24)), f"Essential ink crop margins: {main}")
    require(np.all(foot > 0), f"Workback overlap: {foot}")
    return main.round(1).tolist(), foot.round(1).tolist()


def main():
    count = check_manifest()
    require((HERE / "overprint.svg").read_bytes() == artwork().encode(), "SVG rebuild")
    ist = timezone(timedelta(hours=5, minutes=30))
    instants = ("2026-11-24T07:59:00+00:00", "2026-11-23T12:30:00+00:00")
    deadline, target = [datetime.fromisoformat(i).astimezone(ist) for i in instants]
    require(deadline.strftime("%d %H:%M") == "24 13:29" and target.strftime("%d %H:%M") == "23 18:00",
            "Official close and internal target")
    with Image.open(HERE / "unlettered.png") as input_art:
        art = input_art.convert("RGB")
    output = ROOT / "exports" / FILE
    render = composed(art)
    with Image.open(output) as export:
        require(export.format == "PNG" and export.size == SIZE and export.mode == "RGB", "Opaque native PNG")
        require(export.info["icc_profile"] == ICC and not export.getexif(), "Expected ICC and metadata")
        require(ImageChops.difference(export, render).getbbox() is None, "Decoded pixels")
    buf = BytesIO()
    render.save(buf, format="PNG", icc_profile=ICC, compress_level=8)
    require(buf.getvalue() == output.read_bytes(), "PNG bytes differ")

    close, schedule = close_layer(), workback_layer()
    main, foot = check_fit(close, schedule)
    mask = np.asarray(Image.alpha_composite(close, schedule))
    allowed = np.array([ImageColor.getrgb(ink) for ink in (ACID, CORAL, CYAN, PAPER)])
    recognized = np.any(np.all(mask[:, :, None, :3] == allowed, axis=-1), axis=-1)
    solid = recognized & (mask[:, :, 3] >= 243)
    contrast = (luminance(np.asarray(render)[solid]) + .05) / (luminance(np.asarray(print_texture(art))[solid]) + .05)
    require(np.min(contrast) >= 4.5, f"Lowest solid ink contrast: {np.min(contrast):.2f}")
    print(json.dumps({"sha256_files": count, "sha256_export": digest(output), "rebuild_png_bytes": True,
                      "modeled_placements": 162, "deadline_margins_px": main, "workback_margins_px": foot,
                      "minimum_solid_ink_contrast": round(float(np.min(contrast)), 2)}, indent=2))


if __name__ == "__main__":
    main()
