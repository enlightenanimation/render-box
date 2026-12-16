# Golden image PSNR and percentile tolerance

Verifier · `verifier:golden-image-psnr-and-percentile-tolerance`

Procedural scenes rendered on CPU compared with committed PNGs (PSNR at least 45 dB, max diff 12, 99th percentile 2) and GPU output compared with CPU by percentile and mean difference.

- Source: https://github.com/hyperlogue/catchlight/blob/6f9173dd2b4f44973f61d034c807065cedcb58d4/crates/visual-tests/src/lib.rs
- Also called: GPU CPU parity, golden image test
- 'golden image test' also names, in rank order: `verifier:per-backend-golden-image-pixel-diff-and-ssim`, `verifier:render-gm-cases-and-triage-against-gold-baselines`

## Links

- part of [Catchlight](../repo/hyperlogue--catchlight.md) (`repo:hyperlogue/catchlight`): graph-locators.json: definition read in hyperlogue/catchlight at 6f9173dd2b4f44973f61d034c807065cedcb58d4, crates/visual-tests/src/lib.rs
- part of [FilmCraft](../repo/storytold--filmcraft.md) (`repo:storytold/filmcraft`): read in storytold/filmcraft at 1ccb462c1277: crates/golden/tests/golden.rs

## Linked from

- [Mean RGB error against Cycles reference renders](mean-rgb-error-against-cycles-reference-renders.md) (`verifier:mean-rgb-error-against-cycles-reference-renders`) alternative to this
- [Per-backend golden-image pixel diff and SSIM](per-backend-golden-image-pixel-diff-and-ssim.md) (`verifier:per-backend-golden-image-pixel-diff-and-ssim`) alternative to this
