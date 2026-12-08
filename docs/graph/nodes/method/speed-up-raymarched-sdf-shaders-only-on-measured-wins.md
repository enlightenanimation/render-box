# Speed up raymarched SDF shaders only on measured wins

Method · `method:speed-up-raymarched-sdf-shaders-only-on-measured-wins`

Optimise procedural GLSL by A/B timing with raymarch diagnostics held equal: drop register-spilling local arrays, prune with exact lower bounds, split distance-only from shading paths, cache invariant setup; revert anything not repeatably faster.

- Source: https://github.com/gokayfem/glsl-studies/blob/119144724910b6c8f0f565609c05d7647d769a4a/prompt.md
- Also called: raymarch performance, register spill, sdf optimisation, shader benchmark

## When to use

A procedural SDF or fibre shader is too slow to render studies or previews.

## Decide

Keep only uncontended, repeatable speedups that leave interfaces, defaults and diagnostics unchanged.

## Inputs

Baseline shader; timing harness; diagnostic views (hero, grazing, close-up, off, stress).

## Method

1) Record baseline time and diagnostics (non-finite distances, exhausted steps, overshoot). 2) Apply one optimisation. 3) Re-time and compare diagnostics in every view. 4) Keep only a measured win; else revert. 5) Log the speedup next to the pattern.

## Expected artifact

Faster shader with identical images and diagnostics.

## Check

Diagnostic counts match baseline; timing gain repeats.

## Failure clue

A cleaner-looking change that is neutral or slower, or a pruning bound that is not exact.

## Provenance

https://github.com/gokayfem/glsl-studies/blob/119144724910b6c8f0f565609c05d7647d769a4a/prompt.md

## Links

- alternative to [Hill-climb kernels behind a parity gate](hill-climb-kernels-behind-a-parity-gate.md) (`method:hill-climb-kernels-behind-a-parity-gate`): shader-specific patterns with raymarch diagnostics as the parity check
- part of [glsl-studies](../repo/gokayfem--glsl-studies.md) (`repo:gokayfem/glsl-studies`)
- uses [glsl.render](../op/glsl.render.md) (`op:glsl.render`)
