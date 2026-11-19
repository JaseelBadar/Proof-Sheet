"""Verify the delivered plates, independent rerenders and measured crop replay."""
import hashlib
import io
from itertools import product
from tempfile import TemporaryDirectory
from pathlib import Path

from PIL import Image, ImageChops, ImageCms

from proofs import CAPTURE, FRAME, K, MODEL_STACK_TOP, TX, TY, WIDGET_BOTTOM, comparison, simulations
from render import HERE, NATIVE, PALETTES, filename, profile, render


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_geometry(clean, field):
    bounds = ImageChops.difference(clean, Image.new("RGB", NATIVE, field)).getbbox()
    assert bounds is not None
    left, top, right, bottom = (value/3 for value in bounds)
    # The untouched blue outside this box includes all space owned by the OS.
    # Allow two design units around the contour for the Night keyline and
    # Lanczos support. The following crop checks use the actual pixel bounds.
    assert left >= 40 and top >= 362 and right <= 338 and bottom <= 550, bounds
    for scale, ox, oy in [(FRAME[0]/393, 0, 0), (K, TX, TY)]:
        for zoom, dx, dy in product((0.96, 1, 1.04), (-12, 0, 12), (-20, 0, 20)):
            def place(value, offset, center, shift):
                return center + (scale*value+offset-center)*zoom + shift
            l = place(left, ox, FRAME[0]/2, dx)
            r = place(right, ox, FRAME[0]/2, dx)
            t = place(top, oy, FRAME[1]/2, dy)
            b = place(bottom, oy, FRAME[1]/2, dy)
            assert min(l, FRAME[0]-r) >= 24, (l, r)
            assert t-WIDGET_BOTTOM >= 24 and MODEL_STACK_TOP-b >= 60, (t, b)
    return bounds


def verify():
    with Image.open(CAPTURE) as capture:
        assert capture.size == FRAME
    assert sha(CAPTURE) == "4000960af3c2efce10a4c0326f27484eab8b3d6c1684258fbbaa41242779f42e"
    with TemporaryDirectory() as temporary:
        work = Path(temporary)
        for stock, palette in PALETTES.items():
            name = filename(stock)
            master = HERE / "exports" / name
            with Image.open(master) as clean:
                assert clean.format == "PNG" and clean.mode == "RGB" and clean.size == NATIVE
                icc = clean.info["icc_profile"]
                assert icc == profile()
                assert "srgb" in ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(icc))).lower()
                bounds = check_geometry(clean, palette["field"])
            render(stock).save(work / name, icc_profile=profile(), compress_level=9)
            assert sha(work / name) == sha(master), f"{name} rebuild differed"
            print(f"{stock}   RGB sRGB   native ink bounds {bounds}   54 modeled crops passed")
        for name, make in [("fit-simulations.png", simulations), ("phase07-vs-phase09.png", comparison)]:
            make(work).save(work / name, icc_profile=profile(), compress_level=9)
            assert sha(work / name) == sha(HERE / "review" / name), f"{name} rebuild differed"
        for line in (HERE / "SHA256SUMS").read_text().splitlines():
            expected, path = line.split(maxsplit=1)
            assert sha(HERE / path) == expected, path
    print("Two exports and both review boards rebuilt byte for byte. Release hashes match.")


if __name__ == "__main__":
    verify()
