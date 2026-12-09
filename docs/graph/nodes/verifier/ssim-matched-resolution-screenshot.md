# SSIM against a same-size baseline screenshot

Verifier · `verifier:ssim-matched-resolution-screenshot`

Engine screenshot regression: compute SSIM between a baseline PNG and today's capture only when both have identical original dimensions; never resize, crop or pad to force a match.

- Source: https://github.com/NVIDIA/skills/blob/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/ue-run/SKILL.md
- Also called: SSIM screenshot test, Unreal capture compare, visual regression
- 'visual regression' also names, in rank order: `verifier:remotion-web-renderer-cross-browser-fixture-snapshots`, `method:protect-chosen-game-states-with-screenshot-baselines`, `verifier:cross-engine-frame-diff-with-recorded-review`, `verifier:seeded-deterministic-screenshot-regression`

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`): verifier:ssim-matched-resolution-screenshot locator names 'nvidia skills'
- uses [Unreal Engine](../tool/unreal-engine.md) (`tool:unreal-engine`): read in nvidia/skills at 27b6f9cdf524: skills/ue-run/evals/evals.json names 'unreal'
- verifies [PNG](../format/png.md) (`format:png`): verifier:ssim-matched-resolution-screenshot summary names 'png'

## Linked from

- [Capture engine stills offscreen and verify the PNG before closing](../method/capture-engine-stills-offscreen-and-verify-the-png.md) (`method:capture-engine-stills-offscreen-and-verify-the-png`) uses this
