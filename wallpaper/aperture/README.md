# Aperture for iPhone 15 Pro

An engraved metal surface continues behind the native clock and into a five-vane optical relief. A large date anchors the middle. The target sits beside it, and a separate workback follows the lower optical fold. A crop mark, linked pair and outgoing tray identify the three actions.

- [Clean native PNG](exports/aperture-iphone-15-pro.png)
- [Full canvas at phone size](review/aperture-full-canvas.jpg)
- [Clear and notification-stack simulations](review/aperture-iphone-simulations.jpg)
- [Physical acceptance](ACCEPTANCE.md)

The PNG is 1179 × 2556 and opaque RGB with the supplied sRGB ICC profile. It shows the Handshake close of **24 November 2026, 13:29 IST** and the internal target of **23 November 2026, 18:00 IST**. The three dates share November from the masthead. The actions are 20 Test fit, 22 Verify link and 23 Submit.

## Reproduction and assets

From this directory, use the [Phase 12 rendering environment](../bell-lap/README.md).

```sh
python -B source/optics.py source/aperture-unlettered.png
python -B source/compose.py source/aperture-unlettered.png
python -B source/verify.py
python -B source/review.py
```

The optical relief is drawn from a procedural height field, sampled surface normals, reflection shapes and editable polygon facets. `source/optics.py` generates the unlettered master. `source/compose.py` holds the copy, custom symbols and measured layout. [Syne](https://github.com/google/fonts/tree/main/ofl/syne) is included under the [SIL Open Font License](source/fonts/Syne-OFL.txt). The sRGB profile is carried forward from Phase 12. Open Sans and the existing repository fixtures are used in the review only. `SHA256SUMS` covers the sources, font, artwork, exports and proofs.

The fit test projects the deadline and submission target above the collapsed stack and the workback below it. It covers identity and Phase 07–10 crop transforms with 27 zoom and position perturbations per frame, including circular shortcut fixtures. A taller stack or an expanded list can cover the lower workback. Physical brightness, default import behavior and comprehension remain open.
