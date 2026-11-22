# Source assets and font licenses

| Asset | Role and provenance | License or attribution |
| --- | --- | --- |
| `source/Bell-Lap-plate.png` | Original 1254 × 1254 unlettered Astra kit illustration. Separate Maple Bank and Floodlit Bank panels. | Supplied AI-generated illustration, presented as a simulated multiblock print. The kit identifies the source and supplies the plate. |
| `source/sRGB.icc` | Astra kit profile, embedded byte for byte in both exports. | Embedded sRGB built-in profile. |
| `source/fonts/BarlowCondensed-Bold.ttf` | Deadline date, official time, workback dates and target time. Original kit binary. | [SIL Open Font License 1.1](source/fonts/BarlowCondensed-OFL.txt) |
| `source/fonts/InstrumentSans.ttf` | Action labels at width 100 and weight 610. Original kit variable font. | [SIL Open Font License 1.1](source/fonts/InstrumentSans-OFL.txt) |
| `source/fonts/IBMPlexMono-Medium.ttf` | Handshake scope label. Original kit binary. | [SIL Open Font License 1.1](source/fonts/IBMPlexMono-OFL.txt) |
| `source/registration.json` | Phase 10 Day and Night scale/offset estimates from Astra. Original kit data. | Project measurements from the provided iPhone editor captures. |
| `source/render.py` | Bell Lap production adaptation of Astra's crop, plate and typesetting code. | Project source. |
| `review/Astra-Handoff.md` | Complete production specification and record of modelling assumptions. | Original supplied handoff. |
| `review/bell-lap-iphone-simulated-fit.jpg` | Labeled assembly of the four supplied Bell Lap clear and collapsed fit proofs. | Astra review used the Phase 10 date and clock silhouettes and simulated lock-screen UI. Open Sans in those raster proofs uses the [Apache 2.0 license](../source/assets/preview-fonts/OpenSans-Apache-2.0.txt) and [notice](../source/assets/preview-fonts/OpenSans-NOTICE.txt). |
| `review/bell-lap-native-details.png` | 1:1 crops of the two clean candidate exports. | Same illustration and typography as the exports. |

The original Astra kit archive SHA-256 is `cf3cfb5901a0dc305af546356382958eb43478c5ff0378b5c1484472afffdd8a`. All 41 listed kit hashes were checked against the archive and extracted files. The two shipped PNGs carry the identical hashes of the approved kit studies. See [SHA256SUMS](SHA256SUMS) for the production copies.
