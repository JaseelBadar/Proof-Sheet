# Proof Sheet companion

The companion leads with the approved iPhone simulation and offers both native PNGs, their dated next actions, and installation steps. The separate live clock counts down to `2026-11-24T07:59:00Z`. It keeps the original editions accessible after the cutoff.

```sh
bash site/build.sh
node --test site/tests/countdown.test.mjs
python3 -m http.server 4173 --directory site/dist
```

Open [the local site](http://localhost:4173). The build needs Bash and `sha256sum`. It checks the copied previews, downloads, and both licensed font files and notices. Only the public allowlist reaches `site/dist/`. The pull request workflow runs the repository and public-asset checks, exercises the built site in Chromium and WebKit, and saves screenshots in its `proof-sheet-review` artifact.

## Cloudflare Pages

Create a dedicated Pages project by importing `JaseelBadar/Proof-Sheet`. Authorize the Cloudflare GitHub integration for this repository using its selected-repositories option. Preserve any repositories already selected on an existing installation.

| Pages setting | Value for the engineering phase |
| --- | --- |
| Plan and host | Free plan, assigned `*.pages.dev` hostname |
| Production branch | `main` |
| Framework preset | None |
| Root directory | Repository root |
| Build command | `bash site/build.sh` |
| Output directory | `site/dist` |
| Build watch paths | `site/*`, `wallpaper/exports/*`, `wallpaper/previews/*`, `wallpaper/source/assets/fonts/*` |
| Preview builds | Enable `site/companion` for the first review |

Deploy a branch preview first and verify mobile layout, accessibility, original downloads, UTC and IST behavior, and the expired state. Use the production hostname in the Handshake form after a signed-out test. Run a manual deployment of `site/companion` in Pages if the preview has not been triggered automatically.

[Cloudflare GitHub integration](https://developers.cloudflare.com/pages/configuration/git-integration/github-integration/) · [Build configuration](https://developers.cloudflare.com/pages/configuration/build-configuration/) · [Pages limits](https://developers.cloudflare.com/pages/platform/limits/)
