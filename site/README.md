# Proof Sheet companion

The companion follows the dated print for the official UTC countdown. It shows the first print before the series begins, advances at 13:29 IST on each issue date, and opens the final print as an archive after expiry. Selecting a different day pins it until the viewer returns to the current print. Edition, stock and device select a matching preview and native download. Notification overlays belong to the web simulation. The live clock counts down separately to `2026-11-24T07:59:00Z`. The twenty candidate PNGs and two original downloads remain available after the cutoff.

```sh
bash site/build.sh
node --test site/tests/countdown.test.mjs
python3 -m http.server 4173 --directory site/dist
```

Open [the local site](http://localhost:4173). The build needs Bash and `sha256sum`. It checks the copied previews, downloads, fonts and licenses. Only the public allowlist reaches `site/dist/`. The pull request workflow runs the repository and public-asset checks, exercises the built site in Chromium and WebKit, and saves screenshots in its `proof-sheet-review` artifact. The Phase 07 feature branch is reviewed against its Phase 06 parent. The release instructions below describe the existing promotion workflow.

## Cloudflare Pages Direct Upload

The `proof-sheet` Pages project uses Direct Upload, with `main` as its production branch. The [initial public preview](https://377c7471.proof-sheet.pages.dev) serves the allowlisted build from `77b2bd77eb7825c8c086d8a0f3d4e59973dcdd40`. Review that immutable URL. The [companion branch alias](https://site-companion.proof-sheet.pages.dev) can move when a newer revision is deployed. Cloudflare Git project creation returned `8000011` after repository access was granted. Direct Upload bypasses that integration and preserves the existing static build and Pages headers.

### Enable GitHub Actions deployments

1. In the [Cloudflare account API tokens dashboard](https://dash.cloudflare.com/?to=/:account/api-tokens), select the account containing `proof-sheet`. Choose **Create Token → Custom Token → Get started**. Name it `Proof Sheet Pages CI`. Add the single permission **Account → Cloudflare Pages → Edit**, with **Account Resources → Include → Specific account** set to that account. This grants Pages write access at account scope. Set an expiry appropriate to the submission window.
2. In [Proof-Sheet’s Actions settings](https://github.com/JaseelBadar/Proof-Sheet/settings/secrets/actions), choose **Secrets → New repository secret** and save the token as `CLOUDFLARE_API_TOKEN`. Enter it directly in GitHub.
3. In the [Actions Variables tab](https://github.com/JaseelBadar/Proof-Sheet/settings/variables/actions), create `CLOUDFLARE_ACCOUNT_ID` using the account ID shown in Cloudflare. Set the variable after saving the secret. It enables preview uploads on the two configured review branches.

The **Companion release checks** workflow builds `site/dist`, checks its allowlist and checksums, and runs Chromium and WebKit before publishing. With deployment enabled, qualifying pushes to `site/companion` or `site/cloudflare-direct-upload` publish previews. Before the dispatch workflow reaches `main`, use a fresh push to one of those review branches or re-run a qualifying push run after adding the token and variable. The workflow tests the public deployment in fresh browser sessions and records the verified immutable URL in the run summary. Pull requests run checks without deployment credentials.

### Promote after preview approval

1. Review the immutable preview and the deployment PR. Merge the deployment PR into `site/companion` after approval, then review and merge [the companion PR](https://github.com/JaseelBadar/Proof-Sheet/pull/1) into `main`. Confirm that the merged public inputs match the approved preview. If they differ, deploy and review a fresh preview before proceeding.
2. In GitHub **Actions → Companion release checks → Run workflow**, select `main` and choose `production`. The run verifies the build and uploads it with `--branch main` to `proof-sheet`. The `checks-only` default runs the checks without publishing.
3. Wait for the workflow’s signed-out checks to pass at `https://proof-sheet.pages.dev`. Open that hostname signed out and check the clock, mobile layout, and both downloads before using it in the Handshake form. Keep the commit and deployment ID with the submission. For a subsequent production rollback, select a previously verified production deployment in Pages or revert the release on `main` and dispatch again.

[Cloudflare Direct Upload](https://developers.cloudflare.com/pages/get-started/direct-upload/) · [CI credential setup](https://developers.cloudflare.com/pages/how-to/use-direct-upload-with-continuous-integration/) · [Preview deployments](https://developers.cloudflare.com/pages/configuration/preview-deployments/)
