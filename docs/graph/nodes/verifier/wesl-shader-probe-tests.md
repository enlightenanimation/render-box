# WESL shader probe tests

Verifier · `verifier:wesl-shader-probe-tests`

Small shader programs probe one property each (directional light response, noise continuity across tiles, opaque depth, sun disc occlusion, precision of sun radius and materials, terrain normal transform) so render regressions show as failed numbers, not pictures.

- Source: https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/assets/shaders/tests/
- Also called: gpu probe, noise continuity test, shader unit test

## Links

- part of [LunCoSim](../repo/luncosim--lunco-sim.md) (`repo:luncosim/lunco-sim`)
- verifies [Render lunar terrain from registered elevation and lunar reflectance](../method/render-lunar-terrain-from-registered-elevation-and-lunar-reflectance.md) (`method:render-lunar-terrain-from-registered-elevation-and-lunar-reflectance`)
