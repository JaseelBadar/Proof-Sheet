# Bell Lap

Phase 12 iPhone 15 Pro candidates for the Handshake countdown lock screen. Day is Maple Bank. Night is Floodlit Bank. Select each appearance as a separate wallpaper in iOS.

| File | Purpose |
| --- | --- |
| [Day PNG](exports/bell-lap-day-iphone-15-pro.png) | Clean install image |
| [Night PNG](exports/bell-lap-night-iphone-15-pro.png) | Clean install image |
| [iPhone crop replay](review/bell-lap-iphone-simulated-fit.jpg) | Labeled simulations using Phase 10 framing, captured clock silhouettes and modeled controls |
| [Native details](review/bell-lap-native-details.png) | 1:1 crops for inspecting glyphs, rider, timber and finish stripe |
| [Acceptance checklist](ACCEPTANCE.md) | Physical installation and five-second viewer test |
| [Asset and license manifest](ASSETS.md) | Production provenance and font licenses |
| [SHA-256 manifest](SHA256SUMS) | Source, export and proof integrity |

The official close is **24 November 2026, 13:29 IST** (23 November, 11:59 PM PST). The submission target is **23 November 2026, 18:00 IST**, 19 hours 29 minutes earlier. The printed workback dates are 20 November for Test fit, 22 November for Verify link and 23 November for Submit target. The D−4, D−2 and D−1 marks describe fixed calendar offsets to 24 November. The native clock and the existing companion provide changing time.

## Reproduce the exports

The verified Windows stack is Python 3.13.9, Pillow 12.0.0, FreeType 2.13.3, zlib 1.3.1 and NumPy 2.3.5 from Anaconda's `defaults` channel. Create the environment and run these commands from this directory.

```sh
conda create -n bell-lap --override-channels -c defaults python=3.13.9=h260b955_100_cp313 pillow=12.0.0=py313h4212202_1 freetype=2.13.3=h0620614_0 zlib=1.3.1=h02ab6af_0 numpy=2.3.5=py313h050da96_0
conda activate bell-lap
python -B source/render.py path-to-empty-output-folder
python -B source/verify.py
```

`render.py` defaults to writing into `exports/`. Choose an output directory when comparing before replacement. The verifier checks the committed files against the recorded hashes and a fresh in-memory render, checks the schedule, and measures text and crop clearances. It reports encoder-byte and decoded-RGB matches independently. As a portability check, the Windows PyPI Pillow 12.0.0 wheel (FreeType 2.14.1) produced different glyph pixels in the three Instrument Sans labels. Use the verified stack when restoring a release.

The original Day and Night sections of the unlettered Astra plate have separate crop knots, lower meshes, exposure adjustments and ink palettes in `source/render.py`. The editable programme uses native-pixel baseline anchors and the supplied type. `PROGRAMME_OFFSET` moves the complete programme and rule if new physical evidence warrants a change. Recheck the artwork, approved bounds, reference values and checksums when changing it. Both PNGs are 1179 × 2556, opaque 8-bit RGB with the supplied embedded sRGB ICC profile.

## Candidate verification

| Check | Day | Night |
| --- | ---: | ---: |
| Rebuild matches approved PNG byte for byte on the verified stack | Pass | Pass |
| Minimum solid-glyph contrast against the original composited plate | 6.01:1 | 11.04:1 |
| Modeled placements across six crop transforms and 27 perturbations per transform | 162 | 162 |
| Minimum modeled left / right clearance | 92.5 / 54.0 px | 92.5 / 54.0 px |
| Minimum modeled gap below observed widget row / above assumed stack | 44.5 / 25.8 px | 44.5 / 25.8 px |

The essential text boxes occupy x224–886 and y1430–1688 in source pixels. The model reserves screen y0–938 for the upper system interface and puts the top of the collapsed stack at y1740. The latest registered Phase 10 editor frames were roughly 143% with different horizontal shifts for Day and Night. The simulation includes both latest crops, the matching date and clock silhouettes, example widgets, clear and collapsed states and illustrated shortcuts. Visual review covered the phone-size compositions, 1:1 glyphs, track and rider. Both wheels and a segment of the stripe are visible in the clear simulated crops. The stripe sits near the lower edge in the tight Night replay.

The model clears the specified thresholds. A higher stack, expanded list or media card can obscure the programme. The smaller scope label and dates need a physical read in dim light. The cycling illustration can dominate the initial impression, so use the independent viewer test. Bell Lap installation, default crop, clock styles, adaptive tint, brightness, actual widgets and notifications await the iPhone owner. The Astra handoff retains separate Pixel and Galaxy adaptation grids. Android export and companion integration follow iPhone acceptance.
