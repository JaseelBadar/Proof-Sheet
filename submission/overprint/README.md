# Overprint submission materials

This directory holds the title and description, clean-art cover renderer, and public entry page. The page links the approved Overprint PNG and labeled iPhone simulations. It imports the companion's existing countdown arithmetic and runs as a separate Pages preview.

From the repository root, use the verified Overprint Python environment and the browser test dependencies listed in the [companion test notes](../../site/README.md). Provide an empty output directory for the release.

    python -B submission/overprint/build_release.py path-to-output-directory
    node submission/overprint/verify-page.cjs path-to-output-directory

The PNG uses the approved artwork. The 1600 × 900 cover renders from the same clean file. [Physical iPhone acceptance](../../wallpaper/overprint/ACCEPTANCE.md) is distinct from the labeled simulations and browser tests.
