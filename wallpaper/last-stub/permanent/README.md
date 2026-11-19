# Last Stub · permanent iPhone plates

**Hardware review candidate.** Install [Day](exports/last-stub-permanent-day-iphone.png) or [Night](exports/last-stub-permanent-night-iphone.png) at the default crop. Both are opaque 1179 × 2556 RGB PNGs with the project's embedded sRGB ICC profile.

![Day and Night fit simulations with illustrative system elements](review/fit-simulations.png)

## Reading the ticket

The official close is **23 November 2026 at 11:59 PM PST**, or **24 November at 13:29 IST**. The five dated counterfoils run from November 19 to 23 in India. Find today's date and follow the tabs to the right. The five, four, three, two and one punch marks belong to their respective printed dates. Only the three working commitments extend into labeled tabs.

| November, IST | Commitment |
| --- | --- |
| 20 | Test the fit on the iPhone |
| 22 | Verify the judge-facing project link |
| 23 | Submit by the internal target of 18:00 IST |

Four ordinary counterfoils have a short serrated edge. The coral keeper carries the submission time on a deeper, clipped tab. Day uses a smaller area of straw-colored stock with a dark Barlow Condensed date. Night splits the closing numeral from the month stamp. A cool keyline describes the edge of the dark stock, and the keeper carries the only warm fill. IBM Plex Mono sets the timezone labels. Nominal ink-to-stock contrast is 11.33:1 for Day and 11.09:1 for Night. Submit-tab contrast is 6.73:1 and 7.16:1 respectively.

## Framing from the editor

[Phase 07 capture and Phase 09 crop replay](review/phase07-vs-phase09.png) · [Original iPhone 15 Pro editor capture](../../../design/references/Phase_07_iPhone_15_Pro_editor.png)

The November 19 capture is 944 × 2048. The widget editor ends around y751. Its box crosses the old headline. In the 393-unit Phase 07 source, the horizontal ink rule starts at x39 and ends at x354. In the capture those points lie near x103 and x935. The ticket top at y250 lands around y508. Those three landmarks give a scale near 2.641 capture pixels per design unit, an x offset near zero and a y offset near −152. An independent check places the old y489 seam around y1139, visible in the capture. This is one observed framing.

The new plate spans x42–336 and y364–547 on the 393 × 852 grid. Under the fitted transform its nominal silhouette lands near x111–887 and y809–1292. That leaves about 58 px below the editor's widget box and 57 px at the right edge. The model also checks an unzoomed import, scale perturbations of ±4% and shifts of ±12 px horizontally and ±20 px vertically. The notification stack in the proof starts at y1410 as a test assumption. The real editor capture contains an empty widget slot and no notification stack.

## Rebuild and verify

From the repository root, use Python with Pillow. The reference environment was Python 3.13.9, Pillow 12.0.0, FreeType 2.13.3 and zlib 1.3.1. The renderer selects Pillow's BASIC text layout engine explicitly. All typefaces, licenses, schedule data and the color profile come from the repository.

```sh
python wallpaper/last-stub/permanent/render.py
python wallpaper/last-stub/permanent/proofs.py
python wallpaper/last-stub/permanent/verify.py
```

The verification command rebuilds both plates and both review boards in temporary storage, compares their bytes with the release, checks profile, dimensions and non-background pixel bounds, and exercises 54 simulated crops per stock. [Release hashes](SHA256SUMS) · [Hardware acceptance card](HARDWARE.md)
