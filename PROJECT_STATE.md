# Proof Sheet project state

Last updated November 18, 2026. Phase 03 records the approved Phase 02 production baseline. Start here when resuming the project.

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
2. On `site/companion`, start from the two existing editions. Build a static, responsive page under `site/public/` with the installed proof or a labeled simulation, immediate original-PNG downloads, and the dated milestone plan. Use [site/README.md](site/README.md) for asset staging and deployment.
3. After those basics pass, add an accessible two-edition comparison. If time permits, add a separately labeled live countdown using the canonical instant, refreshing on page return and clamping to zero. At expiry keep both dated editions usable and show that the entry window closed. Retain the 04, 03, 02, and 00 states as design work until their actions and exports are verified.
4. Run the [release checks](tests/README.md) on a branch preview. Confirm the signed-in Handshake mission and any supplemental instructions. Record the actual Gemini contribution and use the remaining Astra review on the installed wallpaper, cover, and judge-facing site.
5. Merge the checked change, deploy the production URL, and complete the [submission checklist](submission/README.md) by the internal target.
