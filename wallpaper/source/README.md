# Proof Sheet production sources

`layouts/` holds the two editable SVG masters. Each has separate layers for paper, countdown, ink, action, and supporting milestones. The material swatches are embedded for portability. Install Newsreader and IBM Plex Mono Medium from `assets/fonts/` before editing text in Inkscape. Use the included original fonts to preserve the optical-size and weight settings.

`editions.json` defines the two dated snapshots. `render_wallpapers.py` regenerates the layered masters and their native PNGs from that file. Edit the JSON or layout generator to make changes that should carry forward across editions. Use the SVGs directly for one-off artwork edits.

The preview renderer uses the clean PNGs as its backgrounds. It draws illustrative clock, widget, and notification layers and makes the comparison board. The preview type lives under `assets/preview-fonts/`.

## Rebuild

Inkscape 1.4, Python 3.10 or newer, Pillow with LittleCMS and RAQM, and NumPy are used for the supplied exports.

```sh
python -m pip install numpy pillow
python render_wallpapers.py exports
python render_previews.py exports --inspection fit-checks
```

The `--split-band-test` flag on the wallpaper renderer writes the tested split-color alternative into a separate output folder. The production exports use the dedicated ink strip.
