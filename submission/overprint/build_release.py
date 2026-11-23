"""Assemble the public entry page and approved wallpaper for a Pages preview."""

import argparse
import hashlib
from pathlib import Path
import shutil

from cover import ART, ROOT, build_cover

HERE = Path(__file__).resolve().parent


def build(destination):
    files = (
        HERE / "index.html",
        HERE / "overprint.css",
        HERE / "overprint-clock.mjs",
        ART / "exports/overprint-iphone-15-pro.png",
        ART / "review/overprint-full-canvas.jpg",
        ART / "review/overprint-iphone-simulations.jpg",
        ART / "source/fonts/Syne.ttf",
        ART / "source/fonts/Syne-OFL.txt",
    )
    destination.mkdir(parents=True, exist_ok=True)
    for file in files:
        shutil.copyfile(file, destination / file.name)
    countdown = destination / "countdown.mjs"
    source = (ROOT / "site/public/countdown.mjs").read_text(encoding="utf-8")
    countdown.write_text(source, encoding="utf-8", newline="\n")
    cover = destination / "overprint-cover.jpg"
    build_cover(cover)
    paths = [destination / file.name for file in files] + [countdown, cover]
    checksum_lines = [f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}" for path in sorted(paths)]
    (destination / "SHA256SUMS.txt").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.output)
