# Bell Lap

Ember and Ion are full-screen iPhone 15 Pro candidates. The two banks fold around the native clock area and cross a checkered finish under a raised gantry. The close and three workback dates sit above the track. Crop, link and send symbols represent the three actions. The numbers, small capitals, symbols and illustration are drawn from editable geometry.

## Exports and proofs

- [Ember PNG](exports/bell-lap-ember-iphone-15-pro.png)
- [Ion PNG](exports/bell-lap-ion-iphone-15-pro.png)
- [Full canvas views](review/bell-lap-full-canvas.jpg)
- [Labeled iPhone crop replay](review/bell-lap-iphone-simulation.jpg)
- [Physical acceptance](ACCEPTANCE.md)

The candidates are opaque 1179 × 2556 RGB PNGs with the same embedded sRGB profile as the Phase 12 baseline. The figures show the official close of 24 November 2026 at 13:29 IST. The send marker shows the planned submission on 23 November at 18:00 IST. The dated Test fit and Verify link steps are 20 and 22 November. The clock in the replay belongs to the simulation.

## Reproduce

From this directory, use the [Phase 12 Windows render environment](../bell-lap/README.md). Run the following commands.

```sh
python -B source/render.py
python -B source/verify.py
python -B source/proof.py ../source/assets/preview-fonts
```

`source/render.py` contains the bank paths, cross-sections, color surfaces, finish geometry, axes and layout. `source/lettering.py` defines the custom glyphs. `source/proof.py` uses the repository's Open Sans under its included Apache 2.0 license for the simulation only. No font files are needed to generate the clean wallpaper. `SHA256SUMS` records the source and export hashes.

The fit model uses six crop transforms spanning identity and Phase 07 to Phase 10, with 27 placement perturbations each. Widgets end at screen y938 and the modeled collapsed stack starts at y1740. Minimum modeled clearance was 70.1 px at the tighter side, 29.9 px below widgets and 34.0 px above the stack. Minimum sampled ink contrast was 8.74:1 for Ember and 10.27:1 for Ion. Actual editor placement, installed brightness, the ordinary notification stack and the five-second reading test require the iPhone.
