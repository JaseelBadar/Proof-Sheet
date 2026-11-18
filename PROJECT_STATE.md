# Proof Sheet project state

Last updated November 19, 2026 (IST). Phase 04 imports the approved Phase 02 production baseline and prepares the companion site work.

## GitHub recovery and verification

[JaseelBadar/Proof-Sheet](https://github.com/JaseelBadar/Proof-Sheet) is private with `main` as its default branch. The import joins the original baseline (`347855709a14482ef783f37634518f5e6e5565e6`) and the prepared import (`8f463093de896c1f541e5608831c294a3489abb8`), whose parent is the original GitHub README commit (`b9d66d32dd3fcd99e7f248c2c75c68084f48688f`). The annotated `phase-02-baseline` tag points to `3478557`. Use that tag to retrieve the approved source and exports.

- Both Git bundles passed verification and contain the same 36-file production tree. Eleven standalone originals independently matched the recovered files byte for byte, including all seven Phase 02 deliverables and all four design references.
- All 28 SHA-256 checks and the source ZIP integrity check passed. Both native PNGs are 1179 × 2556 RGB with an embedded sRGB ICC profile. Both SVGs contain five layers and editable text. A credential scan of the recovered history and archive contents found no matches.
- The preview renderer completed on Windows from the approved PNGs. Both regenerated phone previews and the comparison board showed pixel differences from the originals in this environment. A fresh wallpaper render remains unverified because the baseline Inkscape and font-rendering environment was unavailable. The approved originals passed all byte checks. Keep them as the release assets.
- The repository plan blocks private branch protection and rulesets. Start substantial work on a feature branch, use a pull request into `main`, and retain the rollback tag. Revert with a new commit if needed.

## Creative baseline

Proof Sheet is the selected flagship after the Astra review. Closing Margin remains a fallback study. Proof Sheet pairs a large editorial countdown with a separate official-close row and a dated next action. Vermilion ink withdraws from a fixed left edge in five equal divisions. The action remains charcoal below the band in every edition. The split-color test cut across the lettering and was dropped during Phase 02.

| Token | Approved value |
| --- | --- |
| Display and action type | Newsreader variable with intentional weight and optical size |
| Dates and labels | IBM Plex Mono Medium |
| Simulated phone type | Open Sans, bundled for previews |
| Paper · charcoal · date ink | `#F2ECDE` · `#29241D` · `#5D5244` |
| Vermilion · blind impression · hairlines | `#A22D23` · `#E8E0D1` · `#8D7D67` |
| Design grid · native export | 393 × 852 · 1179 × 2556 opaque RGB with embedded sRGB |
| Content rails · paper-only zones | x28 and x365 · above y248 and below y580, in design units |
| Ink band | x28–365, y429–446. Five-day width 1011 native px. One-day width about 202 native px. The cutoff design specifies a 0.8 design-unit mark. |

The [Phase 02 production specification](design/Proof_Sheet_Design_Spec.md) contains the precise baselines, optical-size settings, colors, and safe areas. Preserve the approved masters when developing the companion. Keep native clock, widgets, Dynamic Island, and bottom controls in device previews only. Physical fit can justify targeted changes with a new proof and updated spec.

## Clock and milestones

| Event | Time or date | Status |
| --- | --- | --- |
| Official entry close | Nov 23, 2026, 23:59 PST · Nov 24, 13:29 IST · `2026-11-24T07:59:00Z` | Canonical countdown instant at the published minute |
| Internal submission target | Nov 23, 2026, 18:00 IST · `2026-11-23T12:30:00Z` | Planned, 19 h 29 min before closing |
| Creative decision and first export | Before the Phase 03 handoff | Proof Sheet selected. Five-day and one-day candidates exported. |
| Five-day edition | Nov 19, 13:29 IST | 120 hours left. Printed action is “Test on iPhone” by Nov 20. |
| iPhone test | By Nov 20, IST | Pending actual-device evidence |
| Verify judge-facing project link | By Nov 22, IST | Pending companion implementation and signed-out check |
| One-day edition | Nov 23, 13:29 IST | 24 hours left. Printed action is “Submit the entry” by 18:00 IST. |
| Save submission confirmation | After upload | Pending |

Treat the PNGs as dated editions that change when the owner manually switches files. Confirm pending actions against the real work before publishing additional editions. Keep the official close distinct from the working submission target. Use `Asia/Kolkata` for explicit IST display and the UTC instant for arithmetic.

## Preserved deliverables

| Path | Contents |
| --- | --- |
| [design/](design/) | Original Phase 02 specification. [Earlier studies](design/references/) contain the concept board, Phase 01 brief, and two fit proofs. |
| [wallpaper/source/](wallpaper/source/) | Two layered, text-editable SVG masters; generator scripts; edition data; original fonts, licenses, and textures. |
| [wallpaper/archive/](wallpaper/archive/) | Original Phase 02 editable ZIP. |
| [wallpaper/exports/](wallpaper/exports/) | Clean 05-day and 01-day native PNGs. |
| [wallpaper/previews/](wallpaper/previews/) | Two simulated phone previews and one edition comparison. |
| [tests/](tests/) | Phase 02 source and asset checksums and the device and browser release checks. |
| [site/](site/) · [submission/](submission/) | Deployment and submission handoffs. |

## Open gates and engineering sequence

1. Install the one-day PNG on Jaseel’s iPhone 15 Pro. Record the clock and crop with one widget row and representative stacked notifications. Ask a fresh viewer to identify the time left, entry close, and next action in five seconds, then ask what the red band measures. Capture a clean installed screenshot for the site.
2. Clone `main` and create `site/companion`. Build a static, responsive page under `site/public/` that leads with the installed proof or a labeled simulation. Provide direct downloads of both original PNGs, the dated milestone plan, and access to both editions. Pair the wallpaper’s editorial typography, spacing, and material palette with restrained motion and clear keyboard focus. Use [site/README.md](site/README.md) for the planned build and Pages settings. The baseline includes deployment instructions. The site implementation, build script, and Pages project are pending.
3. Provide a live countdown to `2026-11-24T07:59:00Z`. Recalculate from the clock on return to the page, clamp to zero, and keep both dated editions downloadable after expiry. Display November 23 at 18:00 IST separately as the internal target. Stage only public assets intentionally selected for release and verify both downloaded PNGs against the baseline hashes. Preserve all bundled font notices. If the site serves a font, check its redistribution terms and ship the required notices.
4. Run the [release checks](tests/README.md) against a Cloudflare Pages branch preview. Check small-screen and desktop layouts, keyboard access, reduced motion, no-JavaScript behavior, deadline and expiry behavior, and performance. Confirm the signed-in Handshake mission and supplemental instructions. Record the actual Gemini contribution and use the remaining Astra review on the installed wallpaper, cover, and judge-facing site.
5. Merge through a pull request, deploy the production URL, verify it and both downloads while signed out, and complete the [submission checklist](submission/README.md) by the internal target.
