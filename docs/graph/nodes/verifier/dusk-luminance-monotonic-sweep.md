# Dusk luminance monotonic sweep

Verifier · `verifier:dusk-luminance-monotonic-sweep`

Shoot a scene at a series of clock times through sunset and dawn, measure mean display luminance of the ground band, and assert no twilight dip and monotonic fall within a tolerance.

- Source: repo:rawprogress/fable-cities src/modules/environment/tests/luminanceSweep.mjs
- Also called: day-night luminance test, sky lighting sweep

## Links

- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`)
- verifies [Build the screenshot loop first, then gate module waves with critics](../method/build-the-screenshot-loop-first-then-gate-module-waves-with-critics.md) (`method:build-the-screenshot-loop-first-then-gate-module-waves-with-critics`)
