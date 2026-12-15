# Render lunar terrain from registered elevation and lunar reflectance

Method · `method:render-lunar-terrain-from-registered-elevation-and-lunar-reflectance`

Build lunar terrain from co-registered DEM and imagery at task scale, synthesise only the missing frequency band with crater and rock statistics, shade with a lunar-Lambert or Hapke-style model with bounded opposition, keep albedo free of baked lighting, and spend shadow resolution on the near cascade.

- Source: https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/docs/research/lunar-surface-rendering.md
- First published 2022-05-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/LunCoSim/lunco-sim)
- Also called: dem enhancement, hapke, lunar rendering, moon terrain, regolith shading

## When to use

A rover-scale or cinematic Moon scene must look right and stay faithful to measured terrain.

## Decide

Geometry for anything whose silhouette, parallax or cast shadow matters; normal maps only for unresolved shading cues; camera effects only after correct lighting.

## Inputs

Stereo or altimeter DEM, calibrated ortho imagery, Sun geometry, target camera.

## Method

Keep DEM and image in one projection and scale; do not present resampling as new detail. Make mesh resolution follow camera distance. Add fractal detail plus crater and rock populations only below the DEM's resolution, deterministic and continuous across tiles. Shade with a lunar-Lambert or Lommel-Seeliger/Lambert blend, add a bounded fitted opposition term, and Hapke terms only when fidelity needs them. Photometrically normalise source images so albedo carries no acquisition shadows. Use physical Sun direction, little fill, exposure that keeps both bright regolith and shadow detail. Prioritise the near shadow cascade and test at low Sun elevation.

## Expected artifact

Stable terrain renders from rover to horizon scale with believable lunar brightness falloff.

## Check

Compare against reference imagery at several phase angles and a low-Sun case; look for doubled crater rims and swimming detail.

## Failure clue

Doubled rims mean DEM and texture are misregistered; washed-out detail near zero phase means the opposition term is too strong.

## Provenance

https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/docs/research/lunar-surface-rendering.md

## Links

- part of [LunCoSim](../repo/luncosim--lunco-sim.md) (`repo:luncosim/lunco-sim`): method:render-lunar-terrain-from-registered-elevation-and-lunar-reflectance provenance names 'luncosim lunco sim'

## Linked from

- [WESL shader probe tests](../verifier/wesl-shader-probe-tests.md) (`verifier:wesl-shader-probe-tests`) verifies this
