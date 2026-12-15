# Compare renderer tiers at equal error, separating noise from bias

Method · `method:compare-renderer-tiers-at-equal-error-separating-noise-from-bias`

Compare a renderer to a reference at two sample counts; if error falls about 4x from 256 to 1,024 samples it is noise-limited and an equal-error speed ratio can be extrapolated, otherwise call it bias-limited and report raw values only.

- Source: https://github.com/codepawl/crucible/blob/182149234edad5b8a123f7a87917ce2d8ef95cbd/bench/tiers/README.md
- First published 2026-10-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/codepawl/crucible)
- Also called: bias vs noise, equal error comparison, path tracer benchmark, relmse

## When to use

Claiming one path tracer or quality tier is N times faster than another at the same quality.

## Decide

Extrapolate only noise-limited cases; never quote a ratio for bias-limited scenes.

## Inputs

Scenes; reference at very high samples; renders at 256 and 1,024 samples; an idle-GPU gate.

## Method

1) Wait for the GPU to be idle before each run. 2) Render every cell three times. 3) Compute relMSE to the reference. 4) If error at 1,024 exceeds 0.4 of error at 256, mark bias-limited. 5) For the rest, extrapolate samples needed to match the target error and compare times.

## Expected artifact

A tier matrix with equal-error ratios or bias flags per scene.

## Check

Repeats agree; contended runs are zero.

## Failure clue

Speed claims from a bias-limited scene, or numbers taken while other jobs used the GPU.

## Provenance

https://github.com/codepawl/crucible/blob/182149234edad5b8a123f7a87917ce2d8ef95cbd/bench/tiers/README.md

## Links

- part of [67.js](../repo/codepawl--67.js.md) (`repo:codepawl/67.js`): read in codepawl/67.js at 182149234eda: bench/tiers/README.md, bench/tiers/equal-error.mjs, bench/tiers/fetch-shim.mjs and 7 more
- uses [blender](../tool/blender.md) (`tool:blender`): read in codepawl/67.js at 182149234eda: bench/tiers/README.md names 'blender'
