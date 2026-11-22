"""Check the clean renders and replay the iPhone crop envelope."""

from datetime import datetime, timedelta, timezone
import hashlib
from io import BytesIO
from itertools import product
import json

import numpy as np
from PIL import Image

from proof import FRAMES
from render import APPEARANCES, FACTOR, HERE, ICC, SIZE, compose, filename, programme

ROOT = HERE.parent
MINIMUM = np.array((48, 48, 24, 24))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_schedule():
    ist = timezone(timedelta(hours=5, minutes=30))
    close = datetime.fromisoformat("2026-11-24T07:59:00+00:00").astimezone(ist)
    target = datetime.fromisoformat("2026-11-23T12:30:00+00:00").astimezone(ist)
    require(close.strftime("%d %H:%M") == "24 13:29", "Official close")
    require(target.strftime("%d %H:%M") == "23 18:00", "Submission target")
    require(close - target == timedelta(hours=19, minutes=29), "Workback buffer")


def verify_hashes():
    lines = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for entry in lines:
        expected, name = entry.split("  ", 1)
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        require(actual == expected, f"SHA-256 mismatch: {name}")
    return len(lines)


def program_mask():
    blank = Image.new("RGB", (SIZE[0] * FACTOR, SIZE[1] * FACTOR))
    programme(blank, {key: (255, 255, 255) for key in ("ink", "secondary", "target", "rail")})
    return np.asarray(blank.resize(SIZE, Image.Resampling.LANCZOS))[:, :, 0]


def fit(bounds):
    left, top, right, bottom = bounds
    half_x, half_y = SIZE[0] / 2, SIZE[1] / 2
    margins = []
    for (scale, tx, ty), zoom, dx, dy in product(FRAMES, (.98, 1, 1.02), (-15, 0, 15), (-18, 0, 18)):
        xl, xr = (scale * np.array([left, right]) + tx - half_x) * zoom + half_x + dx
        yt, yb = (scale * np.array([top, bottom]) + ty - half_y) * zoom + half_y + dy
        margins.append((xl, SIZE[0] - xr, yt - 938, 1740 - yb))
    clear = np.min(margins, axis=0)
    require(np.all(clear >= MINIMUM), f"Minimum modeled clearances {clear}")
    return len(margins), [round(float(value), 1) for value in clear]


def luminance(rgb):
    value = rgb / 255.0
    linear = np.where(value <= .04045, value / 12.92, ((value + .055) / 1.055) ** 2.4)
    return linear @ [.2126, .7152, .0722]


def verify_stock(stock, mask):
    path = ROOT / "exports" / filename(stock)
    rebuilt = compose(stock)
    backdrop = compose(stock, lettering=False)
    with Image.open(path) as delivered:
        require(delivered.size == SIZE and delivered.format == "PNG" and delivered.mode == "RGB", str(path))
        require(delivered.info.get("icc_profile") == ICC, "Embedded sRGB ICC")
        require(not delivered.getexif() and "transparency" not in delivered.info, "Opaque clean wallpaper")
        require(delivered.tobytes() == rebuilt.tobytes(), "Decoded pixels")

    disk = BytesIO()
    rebuilt.save(disk, format="PNG", icc_profile=ICC, compress_level=8)
    require(disk.getvalue() == path.read_bytes(), "Export bytes")
    a, b = np.asarray(rebuilt), np.asarray(backdrop)
    solid = mask >= 246
    fg, bg = luminance(a[solid]), luminance(b[solid])
    ratio = float(np.min((fg + .05) / (bg + .05)))
    require(ratio >= 4.5, f"{stock}: glyph contrast fell to {ratio:.2f}")
    return {"file": path.name, "minimum_solid_ink_contrast": round(ratio, 2),
            "identical_rebuild": True, "sha256": hashlib.sha256(disk.getvalue()).hexdigest()}


def main():
    count_hashes = verify_hashes()
    verify_schedule()
    mask = program_mask()
    y, x = np.where(mask >= 40)
    bounds = (int(x.min()), int(y.min()), int(x.max()) + 1, int(y.max()) + 1)
    count, margins = fit(bounds)
    result = {
        "sha256_verified": count_hashes,
        "bounds": bounds,
        "modeled_placements_per_stock": count,
        "modeled_clearance_px": dict(zip(("left", "right", "widgets", "stack"), margins)),
        "wallpapers": [verify_stock(stock, mask) for stock in APPEARANCES],
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
