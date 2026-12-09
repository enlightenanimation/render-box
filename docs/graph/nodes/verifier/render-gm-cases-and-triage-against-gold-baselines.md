# Render GM cases and triage against Gold baselines

Verifier · `verifier:render-gm-cases-and-triage-against-gold-baselines`

Skia's gate: every registered drawing case (GM) is rendered on each backend and configuration, hashed and uploaded to Gold, where new digests are triaged positive or negative against stored baselines.

- Source: https://github.com/google/skia/blob/9cefb8422eaf8a457dcf6a3214b0bf1ce2d84bbb/site/docs/dev/testing/skiagold.md
- Also called: dm, golden image test, image diff triage, skia gold
- 'golden image test' also names, in rank order: `verifier:golden-image-psnr-and-percentile-tolerance`, `verifier:per-backend-golden-image-pixel-diff-and-ssim`

## Links

- part of [Skia](../repo/google--skia.md) (`repo:google/skia`): verifier:render-gm-cases-and-triage-against-gold-baselines summary names 'skia'
- verifies [PNG](../format/png.md) (`format:png`): read in google/skia at 9cefb8422eaf: site/docs/dev/chrome/blink.md names 'png'
