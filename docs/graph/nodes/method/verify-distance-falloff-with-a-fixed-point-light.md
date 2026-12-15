# Verify distance falloff with a fixed point light

Method · `method:verify-distance-falloff-with-a-fixed-point-light`

A light’s distance test needs fixed emission, orientation, and exposure.

- Source: docs/methods-lighting-shading.md#verify-distance-falloff-with-a-fixed-point-light
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-lighting-shading.md#verify-distance-falloff-with-a-fixed-point-light)

## Decide

Use a point-light model and hold its output, surface orientation, and camera exposure constant during the check. Sample linear values before the display transform.

## Expected artifact

The intended irradiance ratio is 4:1 under the toy inverse-square model. Report patch distance and linear readings, then inspect the held display mapping.

## Check

Set equal test patches facing the light at idealized distances 1 and 2. Compare the physically modeled samples with a display that normalizes each patch separately.

## Provenance

[mmp/pbrt-v4 at pinned source](https://github.com/mmp/pbrt-v4/blob/20e41fd83789f12550e2c31b2047898c9e20e46c/src/pbrt/lights.h) · [Terms](https://github.com/mmp/pbrt-v4/blob/20e41fd83789f12550e2c31b2047898c9e20e46c/LICENSE.txt) (Apache-2.0).
