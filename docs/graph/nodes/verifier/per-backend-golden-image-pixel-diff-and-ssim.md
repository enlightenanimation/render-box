# Per-backend golden-image pixel diff and SSIM

Verifier · `verifier:per-backend-golden-image-pixel-diff-and-ssim`

Renders each physics x renderer x output (RGB, depth, segmentation, albedo) and compares with stored PNG goldens by changed-pixel percent and SSIM, with depth ranges kept in PNG metadata.

- Source: https://github.com/isaac-sim/IsaacLab
- Also called: golden image test, renderer regression, ssim gate

## Links

- alternative to [Golden image PSNR and percentile tolerance](golden-image-psnr-and-percentile-tolerance.md) (`verifier:golden-image-psnr-and-percentile-tolerance`): uses SSIM plus changed-pixel percentage per renderer output channel
- part of [Isaac Lab](../repo/isaac-sim--isaaclab.md) (`repo:isaac-sim/isaaclab`)
- verifies [PNG](../format/png.md) (`format:png`)
