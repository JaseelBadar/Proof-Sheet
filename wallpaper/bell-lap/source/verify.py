"""Audit the clean exports, rerender in memory, and model iPhone framing."""

from datetime import datetime, timedelta, timezone
import hashlib
from io import BytesIO
from itertools import combinations, product
import json

import numpy as np
from PIL import Image, ImageCms, ImageColor, ImageDraw

from render import PROFILE, ROOT, SIZE, SOURCE, STOCKS, background, compose, filename, programme, rule, save

EXPECTED_TEXT = (
    "HANDSHAKE CLOSES", "24 NOV", "13:29 IST", "20 NOV / D−4", "Test fit",
    "22 NOV / D−2", "Verify link", "23 NOV / D−1", "Submit target", "18:00 IST",
)
EXPECTED_BOUNDS = (224, 1430, 886, 1688)
EXPECTED_CLEARANCE = (92.5, 54.0, 44.5, 25.8)
ACCEPTANCE_CLEARANCE = (48, 48, 24, 24)
EXPECTED_CONTRAST = {"day": 6.01, "night": 11.04}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_hashes():
    lines = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for entry in lines:
        digest, relative_path = entry.split("  ", maxsplit=1)
        actual = hashlib.sha256((ROOT / relative_path).read_bytes()).hexdigest()
        require(actual == digest, f"SHA-256 mismatch: {relative_path}")
    return len(lines)


def verify_schedule():
    close = datetime.fromisoformat("2026-11-24T07:59:00+00:00")
    target = datetime.fromisoformat("2026-11-23T12:30:00+00:00")
    ist = timezone(timedelta(hours=5, minutes=30))
    pst = timezone(timedelta(hours=-8))
    expected = ((24, 13, 29), (23, 18, 0), (23, 23, 59))
    instants = (close.astimezone(ist), target.astimezone(ist), close.astimezone(pst))
    require(tuple((d.day, d.hour, d.minute) for d in instants) == expected, "Schedule conversion")
    require(close - target == timedelta(hours=19, minutes=29), "Submission buffer")
    offsets = tuple((close.astimezone(ist).date() - datetime(2026, 11, day).date()).days
                    for day in (20, 22, 23))
    require(offsets == (4, 2, 1), "Workback calendar offsets")


def luminance(rgb):
    value = np.asarray(rgb, dtype=float) / 255
    return np.where(value <= 0.04045, value / 12.92, ((value + 0.055) / 1.055) ** 2.4) @ (
        0.2126, 0.7152, 0.0722,
    )


def inspect_type(stock, plate, image):
    draw = ImageDraw.Draw(plate)
    labels, boxes, contrast = [], [], []
    permitted = Image.new("L", SIZE)
    line, _ = rule(stock)
    ImageDraw.Draw(permitted).line(line, width=2, fill=255)
    for (x, y), label, face, anchor, ink in programme(stock):
        box = draw.textbbox((x, y), label, font=face, anchor=anchor)
        left, top, right, bottom = box
        mask = Image.new("L", (right - left, bottom - top))
        ImageDraw.Draw(mask).text((x - left, y - top), label, font=face, anchor=anchor, fill=255)
        coverage = np.asarray(mask)
        require(np.any((coverage > 0) & (coverage < 255)), f"Missing antialiasing: {label}")
        solid = coverage >= 230
        require(np.any(solid), f"Missing solid glyph pixels: {label}")
        bg = luminance(np.asarray(plate.crop(box))[solid])
        fg = luminance(ImageColor.getrgb(ink))
        contrast.append(float(np.min((np.maximum(bg, fg) + 0.05) / (np.minimum(bg, fg) + 0.05))))
        permitted.paste(mask, (left, top))
        labels.append(label)
        boxes.append(box)

    require(tuple(labels) == EXPECTED_TEXT, f"{stock}: different programme copy")
    for a, b in combinations(boxes, 2):
        require(min(a[2], b[2]) <= max(a[0], b[0]) or min(a[3], b[3]) <= max(a[1], b[1]),
                f"{stock}: overlapping type boxes {a}, {b}")
    bounds = (min(b[0] for b in boxes), min(b[1] for b in boxes),
              max(b[2] for b in boxes), max(b[3] for b in boxes))
    require(bounds == EXPECTED_BOUNDS, f"{stock}: unexpected text bounds {bounds}")
    changed = np.any(np.asarray(plate) != np.asarray(image), axis=2)
    require(not np.any(changed & (np.asarray(permitted) == 0)), f"{stock}: pixels outside ink and rule")
    minimum = round(min(contrast), 2)
    require(minimum == EXPECTED_CONTRAST[stock], f"{stock}: unexpected contrast {minimum}")
    return bounds, minimum


def verify_fit(bounds):
    registered = json.loads((SOURCE / "registration.json").read_text(encoding="utf-8"))
    frames = [
        (1, 0, 0), (1.09964, 0, -190), (1.27371, -102.25, -635.36),
        (1.25366, -84.35, -586.37), registered["day"], registered["night"],
    ]
    left, top, right, bottom = bounds
    cases = []
    for (scale, tx, ty), zoom, dx, dy in product(frames, (0.98, 1, 1.02), (-15, 0, 15), (-18, 0, 18)):
        x = (np.array([left, right]) * scale + tx - SIZE[0] / 2) * zoom + SIZE[0] / 2 + dx
        y = (np.array([top, bottom]) * scale + ty - SIZE[1] / 2) * zoom + SIZE[1] / 2 + dy
        cases.append((x[0], SIZE[0] - x[1], y[0] - 938, 1740 - y[1]))
    margins = np.min(cases, axis=0)
    require(np.all(margins >= ACCEPTANCE_CLEARANCE), f"Fit model below thresholds: {margins}")
    require(np.allclose(margins, EXPECTED_CLEARANCE, atol=0.05), f"Unexpected fit model: {margins}")
    return len(cases), [round(float(margin), 1) for margin in margins]


def verify_export(stock):
    path = ROOT / "exports" / filename(stock)
    with Image.open(path) as image:
        require(image.format == "PNG" and image.size == SIZE and image.mode == "RGB", f"{path}: format")
        require(image.info.get("icc_profile") == PROFILE and "sRGB" in ImageCms.getProfileDescription(
            ImageCms.ImageCmsProfile(BytesIO(PROFILE))
        ), f"{path}: sRGB ICC profile")
        require(not image.getexif() and "transparency" not in image.info, f"{path}: EXIF or transparency")
        plate = background(stock)
        rerender = compose(stock, plate)
        require(image.tobytes() == rerender.tobytes(), f"{path}: rerendered RGB pixels differ")
        bounds, contrast = inspect_type(stock, plate, image)

    encoded = BytesIO()
    save(rerender, encoded)
    byte_match = encoded.getvalue() == path.read_bytes()
    cases, margins = verify_fit(bounds)
    return {
        "file": filename(stock), "png_bytes_match": byte_match, "decoded_pixels_match": True,
        "type_bounds": bounds, "minimum_solid_glyph_contrast": contrast,
        "modeled_frames": cases, "modeled_clearance_px": dict(zip(("left", "right", "widgets", "stack"), margins)),
    }


def main():
    checked_hashes = verify_hashes()
    verify_schedule()
    print(json.dumps({"sha256_verified": checked_hashes,
                      "wallpapers": [verify_export(stock) for stock in STOCKS]}, indent=2))


if __name__ == "__main__":
    main()
