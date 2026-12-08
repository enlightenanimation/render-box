# SSIM against a same-size baseline screenshot

Verifier · `verifier:ssim-matched-resolution-screenshot`

Engine screenshot regression: compute SSIM between a baseline PNG and today's capture only when both have identical original dimensions; never resize, crop or pad to force a match.

- Source: https://github.com/NVIDIA/skills/tree/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/ue-run
- Also called: SSIM screenshot test, Unreal capture compare, visual regression

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`)
- uses [Unreal Engine](../tool/unreal-engine.md) (`tool:unreal-engine`)
- verifies [PNG](../format/png.md) (`format:png`)

## Linked from

- [Capture engine stills offscreen and verify the PNG before closing](../method/capture-engine-stills-offscreen-and-verify-the-png.md) (`method:capture-engine-stills-offscreen-and-verify-the-png`) uses this
