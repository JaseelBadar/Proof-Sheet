# Release checks

## Phase 02 baseline

Run from the repository root to check the original imports and the files extracted from the source package.

```sh
sha256sum -c tests/phase-02-sha256.txt
unzip -t wallpaper/archive/Proof_Sheet_Editable_Source.zip
```

The checksum manifest describes the initial baseline. Compare it against the baseline commit when later revisions intentionally change a file. Use the [source rebuild guide](../wallpaper/source/README.md) in a separate copy since rendering rewrites the generated SVGs and swatches.

## Last Stub candidate

- Run the companion build, countdown unit tests and browser suite described in `site/README.md`. The browser suite checks every edition, stock and device download, the original files, notification placement, centered crop, keyboard access, reduced motion, expiry, failure recovery, and desktop light and mobile dark axe audits.
- Install the one-day candidate on an iPhone and an Android phone. Check the standard clock, an enlarged clock, widgets, a populated notification stack, bright conditions and low brightness. Capture the actual crop on each phone.
- Ask a fresh viewer for the time left, official close and next action within five seconds. Then ask what the single remaining tab means.

## Original iPhone 15 Pro proofs

- Install the clean one-day PNG and inspect the real clock, widgets, standard crop, bottom controls, and both stacked and expanded notifications. Check bright and dim viewing.
- Give a fresh viewer five seconds for the time left, official close, and next action. Ask what the red strip represents after the five-second read.
- Capture a clean installed screenshot and label any remaining illustrations as simulations.

## Companion release

- Check phone and desktop layouts, keyboard focus and activation, reduced motion, and a readable page with JavaScript disabled.
- Download both native PNGs from the deployed site. Check dimensions, embedded sRGB, and bytes against the intended release files.
- Check the official deadline and submission target in another browser timezone. If live behavior is present, exercise just before, exactly at, and after cutoff, and after a background-tab return.
- Open the final production project URL while signed out. Confirm the cover, page, comparison, and both downloads are accessible.
