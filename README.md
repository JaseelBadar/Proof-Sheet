# Proof Sheet

The latest iPhone 15 Pro hardware candidates are [Last Stub · Pressure Sheet](wallpaper/last-stub/full-canvas/README.md). Download [Day](wallpaper/last-stub/full-canvas/exports/last-stub-phase10-day-iphone.png) or [Night](wallpaper/last-stub/full-canvas/exports/last-stub-phase10-night-iphone.png) and follow the [physical test card](wallpaper/last-stub/full-canvas/HARDWARE.md).

Proof Sheet is a set of dated lock screens for Handshake’s **Your Deadline, Your Design: Create a Countdown Lock Screen** challenge. The Phase 07 candidate, **Last Stub**, counts down with dated tear-off tabs. Compare the [design directions](design/Phase_07_Design_Review.md), inspect the [five-day sequence](design/Last_Stub_Proofs.png), or install a [native print](wallpaper/last-stub/exports/). The original vermilion editions are archived below.

| Start here | Location |
| --- | --- |
| Current decisions, workback, and engineering handoff | [PROJECT_STATE.md](PROJECT_STATE.md) |
| Phase 02 production specification | [Design specification](design/Proof_Sheet_Design_Spec.md) |
| Installable 1179 × 2556 PNGs | [Five days](wallpaper/exports/Proof_Sheet_05_Days.png) · [One day](wallpaper/exports/Proof_Sheet_01_Day.png) |
| Simulated device comparison | [Edition comparison](wallpaper/previews/Proof_Sheet_Edition_Comparison.png) |
| Editable layouts and rebuild instructions | [Wallpaper source](wallpaper/source/README.md) |
| Original editable package | [Source ZIP](wallpaper/archive/Proof_Sheet_Editable_Source.zip) |
| Phase 02 checksums and release QA | [Verification](tests/README.md) |
| Site and release preparation | [Cloudflare Pages setup](site/README.md) · [Submission checklist](submission/README.md) |

The two PNGs represent fixed snapshots at 13:29 IST on November 19 and 23, 2026. The entry closes on November 24 at 13:29 IST. The workback targets submission on November 23 at 18:00 IST.

## Git workflow

- Keep `main` ready for review and deployment. Start major changes from its current head on a short branch such as `design/iphone-fit` or `site/companion`.
- Commit each coherent change and push the branch. Bring a branch into `main` through a pull request after checking the diff and the affected artwork or site behavior.
- Keep the Phase 02 baseline commit as the rollback point. Use a new commit to restore a known-good file or revert a merge. Avoid rewriting shared history.
- Use GitHub branch protection for `main` when the private repository plan supports it. Keep force pushes and branch deletion disabled and require a pull request once initial import is complete.
- Update [PROJECT_STATE.md](PROJECT_STATE.md) and [CHANGELOG.md](CHANGELOG.md) when an approved design, artifact, open issue, or release decision changes.
