# Pick video-model speed flags by PSNR against the same-seed quality path

Method · `method:pick-video-model-speed-flags-by-psnr-against-the-same-seed-quality-path`

Rank speed knobs of a local video model by wall time saved and by PSNR/SSIM against the same prompt, size and seed without the flag, then keep a recipe table per clip class.

- Source: https://github.com/alexhegit/h3-spark.c/blob/bbc9ec68850e564d7c34fed996fce6bcabf25a2e/docs/BEST_PRACTICE.md
- First published 2026-08-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/alexhegit/h3-spark.c)
- Also called: psnr floor, speed vs quality knobs, step reuse vs token reduction

## When to use

A local video diffusion model is too slow and you must choose which acceleration flags to ship.

## Decide

Measure each flag alone against the unflagged same-seed render; prefer flags that cut evaluations (residual reuse) over ones that cut tokens on short clips; keep a PSNR floor.

## Inputs

Prompt set per clip class (short, long), fixed seed, baseline render, list of flags.

## Method

1) Render the quality path once per class. 2) Render with one flag at a time, record wall and denoise time. 3) Compute PSNR/SSIM with ffmpeg lavfi against the baseline, including worst frame. 4) Reject flags under the floor (about 24 dB here) or that are slower. 5) Publish a recipe table: ship, faster, draft, smoke.

## Expected artifact

Recipe table of flags with wall time and PSNR/SSIM.

## Check

Worst-frame PSNR stays above the floor; md5 of the ship preset stays stable.

## Failure clue

A flag that saves memory not time; sparse attention passing on long clips but failing short ones.

## Provenance

alexhegit/h3-spark.c docs/BEST_PRACTICE.md at bbc9ec68

## Links

- part of [h3-spark.c](../repo/alexhegit--h3-spark.c.md) (`repo:alexhegit/h3-spark.c`): method:pick-video-model-speed-flags-by-psnr-against-the-same-seed-quality-path provenance names 'alexhegit h3 spark c'
- uses [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`): read in alexhegit/h3-spark.c at bbc9ec68850e: docs/BEST_PRACTICE.md names 'minimax h3'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:pick-video-model-speed-flags-by-psnr-against-the-same-seed-quality-path method names 'ffmpeg'
