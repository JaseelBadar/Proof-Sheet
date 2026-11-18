# Proof Sheet

## Phase 02 production specification

The countdown is printed in red on warm, uncoated stock. A five-division ink band loses one division per day from its right edge. The action block shares the band’s left edge and stays readable as the ink withdraws.

| Snapshot, 2026 | Exact time left | Next action | Later steps |
|---|---:|---|---|
| 19 Nov, 13:29 IST | 120 hours | Test on iPhone by 20 Nov | Verify the project link by 22 Nov. Submit by 23 Nov at 18:00 IST. |
| 23 Nov, 13:29 IST | 24 hours | Submit the entry by 18:00 IST | Save the submission confirmation after uploading. |

The action dates are production commitments for the current workback. The dated editions make no claim that those actions occurred. Confirm the plan against actual progress before using a future snapshot. Handshake closes on **24 Nov 2026 at 13:29 IST**, equivalent to **23 Nov at 23:59 PST** and **24 Nov at 07:59 UTC**. The internal target leaves **19 hours and 29 minutes**. The installed PNG stays at its printed snapshot time until manually switched. [Handshake official rules](https://go.joinhandshake.com/rs/390-ZTF-353/images/Google_%20AI_Skills_Studio_Challenge_Contest_Official_Rules.pdf)

## Grid and typesetting

The masters use a 393 × 852 coordinate grid. Multiply all coordinates by three for the 1179 × 2556 px target. Text positions are baselines. All figures below describe the candidate layout.

| Element | Position and type |
|---|---|
| Page | Content rails at x28 and x365. Crisp hairlines at y272.5, y386.5, and y517.5 mark the countdown, cutoff, and action sections. |
| Entry label | x28, y260. IBM Plex Mono Medium, 11.9 pt, +1.48 tracking. |
| Numeral | x22.7, y379.2. Newsreader 139 pt, weight 450, optical size 72, −2.8 tracking. The glyph side bearing brings the visible zero to x28. |
| Unit and snapshot | Unit at x209, y315.3. Newsreader 31.5 pt, weight 500, optical size 40. Timestamp at x210, y340.5 and y358.5 in Plex Mono 12 pt. |
| Official close | Label at x28, y411.3 in Plex Mono 11.6 pt. Time at x365, y412.9, right-aligned in Newsreader 24.4 pt, weight 550, optical size 28. |
| Ink band | x28–365, y429–446. The 337 pt bed has five equal 67.4 pt divisions. The five-day plate prints all 1,011 px. The one-day plate prints 202 px. The left edge stays fixed. The cutoff design calls for a 0.8 pt red rule at that edge. |
| Action | Label and date at y467.5 in Plex Mono 11.7 pt. The action starts at x27.2, y503 in Newsreader 33.2 pt, weight 550, optical size 32. All action letters remain charcoal on paper. |
| Supporting milestones | Baselines y540 and y567. Dates at x28 in Plex Mono 11.1 pt. Actions at x174 in Newsreader 19 pt, weight 510, optical size 21. |
| System space | Paper only above y248 and below y580. The device simulation assigns y201–236 to widgets and y782–843 to shortcuts and the home indicator. Notification height varies. These are fit targets for this artwork. |

The artwork uses Newsreader and IBM Plex Mono Medium under the SIL Open Font License 1.1. The source package carries the original font binaries and licenses. The simulation uses the bundled Apache-licensed Open Sans files for system text. [Newsreader](https://github.com/productiontype/Newsreader) · [IBM Plex Mono license](https://github.com/google/fonts/blob/main/ofl/ibmplexmono/OFL.txt)

| Color | sRGB | Use |
|---|---|---|
| Uncoated stock | `#F2ECDE` | Warm matte base with light, seeded grain |
| Charcoal | `#29241D` | Primary text, 13.07:1 against nominal stock |
| Date ink | `#5D5244` | Secondary text, 6.47:1 against nominal stock |
| Vermilion | `#A22D23` | Count, action label, and measured ink, 6.07:1 against nominal stock |
| Blind impression | `#E8E0D1` | The span exposed as the band withdraws |
| Hairlines | `#8D7D67` | Section rules, with lighter tones for supporting rows |

Export the clean masters as opaque RGB PNGs at 1179 × 2556 with an embedded sRGB profile. Keep them at native dimensions. The text and rules render from the layered SVGs. Only the paper and ink swatches are raster textures. Device previews are separate 1347 × 2727 illustrations. [Apple iPhone 15 Pro specifications](https://support.apple.com/en-asia/111829)

## Inspection and corrections

| Observed | Production change |
|---|---|
| In the one-day split-color test, the ink boundary sliced through letters in “Submit the entry” and its label. | Moved the ink into its own 17 pt strip above the action. The 05 and 01 editions change the amount of ink without moving or recoloring the action. |
| The initial proof put the headline lower on the screen and used small type for the official date and action. | Raised the entry label and made the closing date and action independent, larger rows. Both are visible above the modeled three-notification list. |
| The original export task and generic “Due” label did not tell the viewer whether work was still pending or why submission was scheduled on the 23rd. | Set the first action to the pending iPhone test. Made “Entry closes” a fixed label and printed the one-day submit target next to “Next action.” |
| The one-day remainder could look like an arbitrary accent viewed alone. | Kept the full bed visible in blind impression, with one remaining red division and the countdown numeral within the same fixed grid. |

Inspected the real PNGs at 100% in typography and ink crops, then at 393 × 852. The standard simulated widget row and stacked notifications leave the entire workback visible on both editions. A centered 4% zoom also leaves it visible in the stack simulation. An expanded three-item list at y520 covers the supporting milestones and leaves the count, close, and action readable. The exports were checked for the exact screen dimensions, RGB mode, sRGB profile, and expected ink width.

The first glance is likely to land on the large red count, then on the deadline and action. The one-day band reads clearly as partly consumed in the side-by-side comparison. Whether a first-time viewer recognizes the ink mechanism from a single installed wallpaper is still the creative question. Fit also depends on the actual iPhone’s selected clock, wallpaper crop, brightness, and notification placement. The next gate is an unprompted five-second read of the one-day PNG on the physical phone. Ask for time left, official close, and next action, then ask what the red area measures. [Apple Lock Screen customization](https://support.apple.com/guide/iphone/create-a-custom-lock-screen-iph4d0e6c351/ios)
