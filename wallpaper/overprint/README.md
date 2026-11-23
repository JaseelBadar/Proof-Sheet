# Overprint

An edge-to-edge chronograph print for the iPhone 15 Pro. An eccentric winding arm links the upper clock area with the original gear train. A wider middle plate is reserved for the close. The deeper lower plate carries larger crop, link and upload marks and the submission time alongside the Submit step.

- [Clean native PNG](exports/overprint-iphone-15-pro.png)
- [Full canvas](review/overprint-full-canvas.jpg)
- [Labeled iPhone simulations](review/overprint-iphone-simulations.jpg)
- [Install and verify](ACCEPTANCE.md)

Official close is 24 November 2026 at 13:29 IST. The owner's submission target is 23 November 2026 at 18:00 IST. The actions are Test fit on 20 November, Verify link on 22 November and Submit on 23 November.

## Reproduce

Use the [Phase 12 Windows Python environment](../bell-lap/README.md) and Node.js with Sharp 0.35.5 available on the Node package path. Run from this directory.

```sh
python -B source/artwork.py source/overprint.svg
node source/raster.cjs source/overprint.svg source/unlettered.png
python -B source/compose.py source/unlettered.png
python -B source/review.py
python -B source/verify.py
```

The source SVG is editable, and `artwork.py` contains its gear paths, hatching, and plate colors. The poster figures use the included Syne and [SIL Open Font License](source/fonts/Syne-OFL.txt). The clean file is opaque 8-bit RGB at 1179 × 2556 with the embedded kit sRGB profile. The original file and proofs are hashed in [SHA256SUMS](SHA256SUMS). The simulated UI appears in the labeled review JPEG.

The verifier replays six crop transforms with 27 zoom and positioning perturbations each. The deadline sits above the modeled collapsed stack. The action row and submission target sit below that stack and between the shortcut fixtures. A taller stack may cover part of the lower plate. The real iPhone import, brightness, usual clock and notification geometry require physical inspection.
