# Companion site handoff

Use static HTML, CSS, and a small JavaScript module. Lead with the actual installed lock screen or a clearly labeled simulation, then the original PNG downloads and the milestone plan. Serve the public page without sign-in. Keep an accessible dated comparison available after the deadline.

## Cloudflare Pages

Create a dedicated Pages project by importing `JaseelBadar/Proof-Sheet` once the first site branch is ready. Authorize the Cloudflare GitHub integration for this repository using its selected-repositories option. Preserve any repositories already selected on an existing installation.

| Pages setting | Value for the engineering phase |
| --- | --- |
| Plan and host | Free plan, assigned `*.pages.dev` hostname |
| Production branch | `main` |
| Framework preset | None |
| Root directory | Repository root |
| Build command | `bash site/build.sh` |
| Output directory | `site/dist` |
| Build watch paths | `site/*`, `wallpaper/exports/*`, `wallpaper/previews/*` |
| Preview builds | Enable for the companion and subsequent release branches |

Implement `site/build.sh` alongside the first page. It should create a fresh `site/dist/` from `site/public/` and copy only the explicitly published asset files from their canonical paths to the URLs used by the page. Check the two download files against the baseline checksums. The output directory is disposable. The wallpaper renderer and its dependencies stay outside deployment.

Deploy a branch preview first and verify mobile layout, accessibility, original downloads, UTC and IST behavior, and the expired state. Use the production hostname in the Handshake form after a signed-out test. This phase records the setup. The Pages project and public URL are engineering-phase deliverables.

[Cloudflare GitHub integration](https://developers.cloudflare.com/pages/configuration/git-integration/github-integration/) · [Build configuration](https://developers.cloudflare.com/pages/configuration/build-configuration/) · [Pages limits](https://developers.cloudflare.com/pages/platform/limits/)
