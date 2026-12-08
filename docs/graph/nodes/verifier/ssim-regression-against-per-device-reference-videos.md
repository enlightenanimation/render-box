# SSIM regression against per-device reference videos

Verifier · `verifier:ssim-regression-against-per-device-reference-videos`

GPU end-to-end tests generate videos with fixed settings and compare them by SSIM to reference videos stored per device and attention backend; references are re-seeded only deliberately.

- Source: https://github.com/hao-ai-lab/FastVideo/blob/main/fastvideo/tests/ssim/
- Also called: reference video test, video SSIM regression

## Links

- part of [FastVideo](../repo/hao-ai-lab--fastvideo.md) (`repo:hao-ai-lab/fastvideo`)
- uses [SSIM](ssim.md) (`verifier:ssim`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)

## Linked from

- [Re-seed a quality or performance baseline only after backup and review](../method/reseed-a-quality-or-performance-baseline-only-after-backup-and-review.md) (`method:reseed-a-quality-or-performance-baseline-only-after-backup-and-review`) uses this
