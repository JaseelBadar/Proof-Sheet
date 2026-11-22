"""Audit the optical render, typography, hashes, and registered crop envelope."""

from datetime import datetime, timedelta, timezone
import hashlib
from io import BytesIO
from itertools import product
import json

import numpy as np
from PIL import Image

from compose import FILE, HERE, ICC, ROOT, SIZE, close_layer, overlay, type_layer, workback_layer
from optics import render

FRAMES = (
    (1, 0, 0), (1.09964, 0, -190), (1.27371, -102.25, -635.36), (1.25366, -84.35, -586.37),
    (1.4325771114358932, -203.9240060854121, -1042.6222999274976),
    (1.4327823177084529, -169.67158224559944, -1042.9009497850736),
)


def check(test, detail):
    if not test:
        raise ValueError(detail)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hashes():
    manifest = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for line in manifest:
        checksum, name = line.split("  ", 1)
        check(digest(ROOT / name) == checksum, f"SHA-256: {name}")
    return len(manifest)


def luminance(samples):
    srgb = samples / 255.0
    linear = np.where(srgb <= .04045, srgb / 12.92, ((srgb + .055) / 1.055) ** 2.4)
    return linear @ (.2126, .7152, .0722)


def fit(bounds):
    left, top, right, bottom = bounds
    half_x, half_y = SIZE[0] / 2, SIZE[1] / 2
    minimums = []
    for (scale, tx, ty), zoom, dx, dy in product(FRAMES, (.98, 1, 1.02), (-15, 0, 15), (-18, 0, 18)):
        xl, xr = (np.array([left, right]) * scale + tx - half_x) * zoom + half_x + dx
        yt, yb = (np.array([top, bottom]) * scale + ty - half_y) * zoom + half_y + dy
        minimums.append((xl, SIZE[0] - xr, yt - 938, 1740 - yb))
    margin = np.min(minimums, axis=0)
    check(np.all(margin >= (48, 48, 24, 24)), f"Modeled clearances: {margin}")
    return len(minimums), dict(zip(("left", "right", "widgets", "stack"), np.round(margin, 1)))


def fit_workback(alpha):
    """Project footer ink around the modeled stack and circular shortcuts."""
    ink_y, ink_x = np.where(alpha >= 40)
    half_x, half_y = SIZE[0] / 2, SIZE[1] / 2
    clear = np.full(4, np.inf)
    for (scale, tx, ty), zoom, dx, dy in product(FRAMES, (.98, 1, 1.02), (-15, 0, 15), (-18, 0, 18)):
        x = (scale * ink_x + tx - half_x) * zoom + half_x + dx
        y = (scale * ink_y + ty - half_y) * zoom + half_y + dy
        shortcut = min(float(np.min(np.hypot(x - center, y - 2317) - 76)) for center in (224, 954))
        clear = np.minimum(clear, (x.min(), SIZE[0] - x.max(), y.min() - 2004, shortcut))
    check(np.min(clear) > 0, f"Modeled workback clearances: {clear}")
    return dict(zip(("left", "right", "below_stack", "shortcuts"), np.round(clear, 1)))


def main():
    verified = hashes()
    close = datetime.fromisoformat("2026-11-24T07:59:00+00:00")
    target = datetime.fromisoformat("2026-11-23T12:30:00+00:00")
    ist = timezone(timedelta(hours=5, minutes=30))
    check(close.astimezone(ist).strftime("%d %H:%M") == "24 13:29", "Official close")
    check(target.astimezone(ist).strftime("%d %H:%M") == "23 18:00", "Submission target")
    artwork = render()
    with Image.open(HERE / "aperture-unlettered.png") as stored:
        check(artwork.tobytes() == stored.tobytes(), "Unlettered optics rebuild")
    final = overlay(artwork)
    path = ROOT / "exports" / FILE
    with Image.open(path) as shipped:
        check(shipped.size == SIZE and shipped.format == "PNG" and shipped.mode == "RGB", "PNG format")
        check(shipped.info.get("icc_profile") == ICC, "Embedded sRGB profile")
        check(not shipped.getexif() and "transparency" not in shipped.info, "Clean opaque PNG")
        check(final.tobytes() == shipped.tobytes(), "Decoded pixel comparison")
    rebuilt = BytesIO()
    final.save(rebuilt, format="PNG", icc_profile=ICC, compress_level=8)
    check(rebuilt.getvalue() == path.read_bytes(), "Deterministic PNG")
    mask = np.asarray(type_layer())
    y, x = np.where(np.asarray(close_layer())[:, :, 3] >= 40)
    bounds = (int(x.min()), int(y.min()), int(x.max()) + 1, int(y.max()) + 1)
    cases, margin = fit(bounds)
    footer = fit_workback(np.asarray(workback_layer())[:, :, 3])
    # Decorative hairlines have their own lower luminance. Measure solid copy
    # and icon ink independently so the decorative rule cannot skew the result.
    solid = (mask[:, :, 3] >= 245) & (mask[:, :, 0] >= 180)
    foreground = luminance(np.asarray(final)[solid])
    background = luminance(np.asarray(artwork)[solid])
    contrast = float(np.min((foreground + .05) / (background + .05)))
    check(contrast >= 4.5, f"Minimum solid-glyph contrast {contrast:.2f}")
    print(json.dumps({"checksums_verified": verified, "png_byte_match": True, "png_sha256": digest(path),
                      "deadline_bounds": bounds, "modeled_cases": cases, "deadline_clearance_px": margin,
                      "workback_clearance_px": footer,
                      "min_sampled_ink_contrast": round(contrast, 2)}, indent=2))


if __name__ == "__main__":
    main()
