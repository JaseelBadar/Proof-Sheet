"""Verify the Phase 10 exports, typography and framing assumptions."""
import argparse
from datetime import timedelta, timezone
from hashlib import sha256
import io
from itertools import combinations
from pathlib import Path

import numpy as np
from PIL import Image, ImageCms

from framing import DAY, EDGE_GUTTER, NIGHT, NATIVE, STACK_TOP, UPPER_LIMIT, WIDGET_BOTTOM, scenarios
from printwork import CLOSE, DAYS, HERE, PACIFIC, PLAN, TARGET, local_time, pacific_time, profile, write_png
from proofs import comparison, crop_board, system_overlay
from render import BOUNDS, RENDERERS, filename
from studies import study_board


SOURCE_X = (126, 252, 429, 546, 738, 990)
SOURCE_Y = (1092, 1431, 1431, 1431, 1431, 1092, 1170, 1641)
MEASUREMENTS = (
    (DAY, (58, 219, 444, 593, 838, 1159), (756, 1187, 1187, 1187, 1187, 756, 855, 1455)),
    (NIGHT, (74, 232, 453, 598, 841, 1158), (783, 1207, 1207, 1207, 1207, 783, 881, 1472)),
)
CAPTURE_HASHES = (
    "4e0f9b8b89ee2fd46361dc1dc401e392d6f796b8d4b2bd8af51bbbea254e0256",
    "ecd5629eb7649b30281772671db93f4176c2ff028b74e1b298dbf7c08fbc96ca",
)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify_rebuild(image, path):
    with io.BytesIO() as buffer:
        write_png(image, buffer)
        assert sha256(buffer.getbuffer()).hexdigest() == digest(path), path


def check_registration():
    for frame, screen_x, screen_y in MEASUREMENTS:
        predicted_x = np.array(SOURCE_X) * frame.scale + frame.tx
        predicted_y = np.array(SOURCE_Y) * frame.scale + frame.ty
        error = np.concatenate((predicted_x - screen_x, predicted_y - screen_y))
        assert np.max(np.abs(error)) < 2.4, error
        assert frame.scale * 1008 + frame.tx >= NATIVE[0], "Phase 09 right edge is off-frame"
        print(f"Editor registration residual <= {np.max(np.abs(error)):.2f} native px")


def check_schedule():
    assert CLOSE.astimezone(timezone.utc).isoformat() == "2026-11-24T07:59:00+00:00"
    assert TARGET.astimezone(timezone.utc).isoformat() == "2026-11-23T12:30:00+00:00"
    assert CLOSE - TARGET == timedelta(hours=19, minutes=29)
    assert PACIFIC.isoformat() == "2026-11-23T23:59:00-08:00"
    assert [(CLOSE - date).days for date in DAYS] == [5, 4, 3, 2, 1]
    assert PLAN == {20: "Test fit", 22: "Verify link"}


def check_content(stock, plate):
    names = plate.content.keys()
    assert {"HANDSHAKE CLOSES", local_time(), pacific_time(), "Submit", "23 Nov · 18:00 IST",
            *PLAN.values(), "19", "20", "21", "22",
            "24 Nov" if stock == "day" else "24"} <= names
    minima = {}
    for label, (group, bounds, color, contrast) in plate.content.items():
        l, t, r, b = bounds
        x0, y0, x1, y1 = BOUNDS[stock]
        assert x0 <= l < r <= x1 and y0 <= t < b <= y1, (stock, label, bounds)
        assert contrast >= 4.5, (stock, label, color, contrast)
        minima[group] = min(minima.get(group, contrast), contrast)

    for (a, (_, (l1, t1, r1, b1), _, _)), (b, (_, (l2, t2, r2, b2), _, _)) in combinations(
            plate.content.items(), 2):
        assert min(r1, r2) <= max(l1, l2) or min(b1, b2) <= max(t1, t2), (stock, a, b)
    print(stock, "minimum sampled glyph contrast", {k: round(v, 2) for k, v in minima.items()})


def check_clearance(stock):
    lowest_headroom = lowest_stack_gap = smallest_gutter = float("inf")
    for frame in scenarios():
        l, t, r, b = frame.bounds(BOUNDS[stock])
        gutter = min(l, NATIVE[0]-r)
        assert gutter >= EDGE_GUTTER and t >= UPPER_LIMIT and b < STACK_TOP, (stock, l, t, r, b)
        lowest_headroom = min(lowest_headroom, t-WIDGET_BOTTOM)
        lowest_stack_gap = min(lowest_stack_gap, STACK_TOP-b)
        smallest_gutter = min(smallest_gutter, gutter)
    print(f"{stock} 108 modeled crops: {smallest_gutter:.1f}px side, {lowest_headroom:.1f}px widget, "
          f"{lowest_stack_gap:.1f}px stack minimum margins")


def verify(captures):
    check_registration()
    check_schedule()
    for stock, render in RENDERERS.items():
        export = HERE / "exports" / filename(stock)
        with Image.open(export) as candidate:
            assert candidate.format == "PNG" and candidate.mode == "RGB" and candidate.size == NATIVE
            icc = candidate.info["icc_profile"]
            assert icc == profile()
            description = ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(icc)))
            assert "srgb" in description.lower(), description
            candidate.verify()
        plate = render()
        check_content(stock, plate)
        check_clearance(stock)
        verify_rebuild(plate.image, export)
        overlay = system_overlay(stock, True)
        assert overlay.mode == "RGBA" and overlay.getpixel((589, 1265))[3] == 0

    boards = {
        "phase10-art-direction-studies.png": study_board(),
        "phase10-fit-simulations.png": crop_board(HERE / "exports"),
    }
    if captures:
        assert tuple(digest(path) for path in captures) == CAPTURE_HASHES
        boards["phase09-vs-phase10.png"] = comparison(HERE / "exports", captures)
    for name, image in boards.items():
        verify_rebuild(image, HERE / "review" / name)

    for line in (HERE / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        checksum, asset = line.split(maxsplit=1)
        assert digest(HERE / asset) == checksum, asset
    print("Both RGB ICC sRGB PNGs, rebuilt review boards and release hashes passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", type=Path, nargs=2, metavar=("DAY", "NIGHT"))
    verify(parser.parse_args().captures)
