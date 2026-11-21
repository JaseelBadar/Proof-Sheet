# Last Stub · Pressure Sheet

Phase 10 hardware candidates for iPhone 15 Pro. [Day wallpaper](exports/last-stub-phase10-day-iphone.png) · [Night wallpaper](exports/last-stub-phase10-night-iphone.png) · [Physical test card](HARDWARE.md)

![Phase 10 Day and Night iPhone simulations](review/phase10-fit-simulations.png)

## What the wallpaper says

Handshake closes **24 Nov 2026 at 13:29 IST**, the same instant as **23 Nov at 11:59 PM PST**. The team targets **Submit on 23 Nov at 18:00 IST**, 19 hours and 29 minutes earlier. The date rail is a permanent five-day workback from 19–23 November. The five decreasing sets of punch marks correspond to the days left at 13:29 IST on each printed date. November 20 carries **Test fit**, November 22 **Verify link**, and November 23 **Submit**. The wallpaper shows the plan. The companion supplies the changing days, hours, minutes and seconds, with the earlier dated tear-off prints available there.

## Art direction

![Pressure Sheet and Exposure studies replayed at the same measured crop](review/phase10-art-direction-studies.png)

| Criterion | A · Pressure Sheet | B · Exposure |
| --- | --- | --- |
| Originality and narrative | A torn ticket leaves actual recesses in the print bed. Five dates step down to one keeper. | Bands narrow into a slit of light. The journey reads across the display, but it takes a second look to connect the bands to the dates. |
| Immediate comprehension | The date and time read in one sweep and the broad orange tab carries an unmistakable verb. | Date and time read, but the slit draws the eye ahead of the action. |
| Type and color | Newsreader makes the date read like a printed date. Instrument Sans gives the adjacent time and action a distinct, sturdy voice. Plum and flax feel suited to a photographed material. | The light lettering is crisp on petrol. At small scale the repeating diagonals and glowing destination compete with action copy. |
| Native fit and notifications | The ticket stays inside the measured frame. The recessed marks continue behind prospective notifications with low contrast. | Essential information occupies the same safe band, but the bright diagonal can interfere with dates and a translucent stack. |
| Polish and feasibility | The material, edge quality and typographic spacing can be refined in the existing deterministic renderer workflow. | Making the aperture and beam feel convincing would need another iteration, and the semantic link to the milestones still needs work. |

**Pressure Sheet advances.** The Day palette moves from cobalt, yellow and coral to an aubergine bed, pale flax paper and a persimmon keeper. Warm reflected light leaks into the field. Four torn shapes draw the eye downward while the shadow and tonal range taper through the region where alerts can appear. Day uses the original ticket seam as the organizing line for the five dates.

Night puts the local deadline into a large, pale date stamp on the left and the target on a shorter, backlit copper piece to the right. Five pin marks register the workback along a separate horizontal plane. Below, the four dark impressions angle outward while the remaining cut transmits a shallow shaft of warm light over the viridian bed. The area behind the clock and widgets stays dark in both stocks to support light native type and the tinted clock seen on this phone.

Newsreader at weight 555 and optical size 52 gives the date a beveled silhouette with enough weight at phone scale. Instrument Sans at 620 and 700 provides compact, legible action labels and a stronger time. IBM Plex Mono Medium sets zones and short production labels. The project includes the unmodified SIL OFL 1.1 font files and corresponding licenses. Open Sans, Apache 2.0, is used for the illustrative system layer. [Newsreader](https://github.com/productiontype/Newsreader) · [Instrument Sans license](https://github.com/Instrument/instrument-sans) · [IBM Plex Mono license](https://github.com/google/fonts/blob/main/ofl/ibmplexmono/OFL.txt)

### What carried over from the four references

- **Spiti Valley.** The road, travel objects and location read as one world and give the itinerary a direction. The checklist and itinerary split attention, the small script needs inspection, and their bottom placement competes with alerts and shortcuts.
- **Nursing semester.** The recurring nurse geese make the entry personal and recognizable. The column carries a lot of copy and the stickers crowd the clock and interrupt some rows. An exact next action takes longer to locate than the title.
- **Savings quest.** The glowing path makes progress legible as a journey and the chest gives it a destination. The large percentage reads as a status that the static wallpaper cannot refresh. The small steps, icons and chest use much of the probable notification band. Last Stub borrows the idea that progress should change a physical relationship in the scene.
- **Career prep.** The blurred room gives the screen one consistent atmosphere and keeps its upper portion quiet. The lower glass panel behaves like a densely packed list. Its tiny pictograms, low-contrast details and low placement make it vulnerable to overlaid alerts.

These are submission images, so their actual installed crops and the origin of their artwork are unverified. Some lookalike or unevenly detailed pictograms, heavy outlines and composited-looking edges contribute visual noise regardless of how they were produced.

## Physical evidence and projection

![Phase 09 phone editor captures beside Phase 10 crop replays](review/phase09-vs-phase10.png)

The November 21 Day and Night screenshots are 1179 × 2556. The old ticket top lands around y756 and y783. The empty widget slot ends around y938 on both, overlapping the old masthead and part of the date tier. The large clock editor frame occupies approximately y301–650. The native date, clock, flashlight and camera have installed counterparts. Cancel, Add, widget and clock outlines, resize handle, Add Widgets text, Pinch Photo to Crop, appearance options and shortcut remove badges belong to the editor. Both source screenshots are editor views with an empty widget slot.

An affine registration with isotropic scale uses the left edge, the centers of four perforation joins, the cut upper-right corner, the headline ink rule and the bottom of the keeper. The measured pairs are in [verify.py](verify.py). Axes are in native PNG pixels with the top-left origin. The earlier Phase 07 capture implied only about 110% zoom and could not predict what happened here.

| Phase 09 editor capture | Scale | x offset | y offset | Original x1008 right edge | Phase 10 key shape in replay |
| --- | ---: | ---: | ---: | ---: | --- |
| Day | 1.27371 | −102.25 | −635.36 | x1182 | x104–1082, y1038–1520 |
| Night | 1.25366 | −84.35 | −586.37 | x1179 | x119–1082, y1057–1539 |

The two observations differ, and their import gesture history and phone settings are unknown. I moved the source artwork's center to x182 on the 393-unit grid, toward the center that these imports actually show. The essential composition occupies about y437–565, with the artwork extending to the whole canvas through the background. The fit checks use both measured maps, the earlier map re-expressed on this screen and a native-size map. Each gets 27 perturbations around the screen center. The tests reserve y0–1008 above the art, side gutters of at least 66 px and a modeled collapsed stack from y1740. The stack's position comes from a test assumption. Its installed position is still unknown.

The 108 scenarios per stock left worst-case margins of 72 px at the sides, 74 px below the editor's widget boundary and 19 px above the modeled stack, rounded to the nearest pixel. The lowest sampled text contrast was 6.80:1 in Day and 7.65:1 in Night. Both PNGs and all three review boards rebuilt byte for byte in the reference environment.

### Remaining weaknesses

- Long or expanded notification lists, media panels and Live Activities can encroach on the band. The focused art zone preserves the content through the modeled collapsed stack. The real stack remains the practical boundary.
- The smallest timestamps and milestone labels carry essential distinctions at low brightness. Ink-to-surface contrast passes on source pixels, but the measured crops and software contrast cannot establish OLED readability. The translucent adaptive clock in the screenshots can pick a tint very different from the light clock in the simulations.
- The largest native clock below the fallback test envelope can overtake the composition. Both default imports must be captured again with the current system setting to discover whether their framing changes in response to the new artwork.
- Time's physical trace should be readable without an explanation. The material effect is strongest in Day. Night's dark relief may lose detail in dim conditions. The five-second test should establish what the unprompted viewer finds first.
- Android still uses its earlier separately composed 1080 × 2400 dated prints. Its clock, widgets and alert placement warrant their own capture and design grid before this art direction is adapted. No Phase 10 Android fit claim is made.

## Edit, rebuild and verify

The composition is editable in [render.py](render.py), the typography and schedule access live in [printwork.py](printwork.py), and measured replay lives in [framing.py](framing.py). The system overlay is generated separately in [proofs.py](proofs.py). The native clean exports contain only artwork and the printed workback.

Reference environment used Python 3.13, Pillow 12.0.0 and NumPy 2.3.5. Run these at the repository root.

```sh
python wallpaper/last-stub/full-canvas/studies.py
python wallpaper/last-stub/full-canvas/render.py
python wallpaper/last-stub/full-canvas/proofs.py
python wallpaper/last-stub/full-canvas/verify.py
```

For a full comparison rebuild, add `--captures <Day-editor-PNG> <Night-editor-PNG>` to both proof and verify commands. The raw screenshots are retained locally. The recorded comparison uses cropped portions of the two originals with the same viewport window applied to the new replays.
