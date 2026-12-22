# Vivek Teja · Intelligence Lab

This package recreates the approved cinematic artwork using independent project images, a small animated SVG, and GitHub-compatible README markup. No custom JavaScript or CSS runs on GitHub itself.

## Install safely

1. Download a backup of the current profile repository.
2. Extract this package. Copy the contents of the profile directory into the root of your existing `vivekteja0308-007` repository (main branch).
3. Remove only the superseded workflow files: `metrics.ylm`, `profile.ylm`, `pacman.yml`, `snake.yml`, `quote.yml` and `update.yml` under `.github/workflows/`. Keep the new `profile.yml`. The old files are in your backup.
4. Commit the files. If GitHub rejects a push because of branch protection, use a pull request and merge the changes.
5. Open Actions → Refresh profile assets → Run workflow → main. After the two jobs succeed, refresh the profile. The daily scheduled workflow runs around 00:17 UTC (05:47 IST).
6. If the job cannot publish, check repository Actions permissions and branch protection. Do not disable protective settings automatically. Use a reviewed pull request or approve the automation through the normal repository configuration.

## What changes

- The original Pac-Man and snake actions now generate in a single read-only job. A separate publishing job receives only the five expected SVG files and commits them to assets/live. The output branch is left alone.
- Metrics come from the public GitHub API. Statistics and images that initially show a waiting message are replaced only after a successful run.
- GitHub stats, trophies, streak, activity and profile summary remain external widgets. Their availability is provider-dependent.
- The old placeholder workflows had no actual update logic and are replaced. The misspelled .ylm files were not valid GitHub workflow extensions.
- go.sum is kept unchanged. No Go build is present in the supplied archive.
- The original contact buttons had placeholder URLs and email. Add your real public links in README.md. Project links for Morvin-Axon and Solar Flare Forecasting need their actual repositories.
- Roadmap items are presented as goals until their completion is confirmed.

## Security & maintenance

The workflow uses the built-in GitHub token. No personal access token is required for this design. Its third-party generators run with read-only repository permissions, while publication is limited to generated files. The action references are the upstream project versions (Pac-Man uses main, Snake uses v3); review and pin trusted full commit SHAs if your repository requires immutable actions. The first remote run must be verified in Actions; the local package does not claim a successful GitHub run.

Avoid uploading passwords, credentials or .env files. Do not grant organization-wide rights. If action policies block an upstream action, review the specific policy rather than disabling protections.

The local preview shows the selected content and artwork at a GitHub-like width, with external widgets clearly represented as pending. GitHub may render spacing slightly differently. The static hero and project artwork are original AI-generated design assets; the signal SVG and contribution graphics are animated.

## Version 2 visual system

- Original approved cinematic hero and project artwork are preserved.
- The Intelligence Core and analytics sculpture are rendered in Blender from animated three-dimensional geometry and real lighting, then encoded as looping GIF assets. A static still is included for each.
- The remaining project artwork and section headers are high-resolution still images. Technology, achievement and roadmap panels are SVGs with their actual text equivalents in expandable README sections.
- The decorative analytics sculpture is illustrative artwork and never represents measured GitHub values. The live metrics and contribution visualizations remain separate.
- GitHub controls image rendering and may not honor every media-query preference. The offline HTML preview demonstrates playback locally. The first real Actions run and all external widgets still require live verification.
