# Golden image PSNR and percentile tolerance

Verifier · `verifier:golden-image-psnr-and-percentile-tolerance`

Procedural scenes rendered on CPU compared with committed PNGs (PSNR at least 45 dB, max diff 12, 99th percentile 2) and GPU output compared with CPU by percentile and mean difference.

- Also called: GPU CPU parity, golden image test

## Links

- part of [FilmCraft](../repo/storytold--filmcraft.md) (`repo:storytold/filmcraft`)
- verifies [PNG](../format/png.md) (`format:png`)

## Linked from

- [Mean RGB error against Cycles reference renders](mean-rgb-error-against-cycles-reference-renders.md) (`verifier:mean-rgb-error-against-cycles-reference-renders`) alternative to this
- [Per-backend golden-image pixel diff and SSIM](per-backend-golden-image-pixel-diff-and-ssim.md) (`verifier:per-backend-golden-image-pixel-diff-and-ssim`) alternative to this
