# Separate angle of incidence from material color in a lighting test

Method · `method:separate-angle-of-incidence-from-material-color-in-a-lighting-test`

Rotating a probe can change its brightness even when the surface material is unchanged.

- Source: docs/methods-lighting-shading.md#separate-angle-of-incidence-from-material-color-in-a-lighting-test
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-lighting-shading.md#separate-angle-of-incidence-from-material-color-in-a-lighting-test)

## Decide

Keep light direction, base material and camera exposure fixed. Rotate the probe normal independently when examining the incidence-angle effect.

## Expected artifact

The expected normal-incidence relative response is 1 and the 60° response is 0.5. Check that the material inputs and geometric normals match the intended intervention.

## Check

Use ideal diffuse probes at 0° and 60° to a collimated direction. Compare linear values with a control that changes the material tint to imitate dimming.

## Failure clue

Compare linear values with a control that changes the material tint to imitate dimming.

## Provenance

[AcademySoftwareFoundation/OpenShadingLanguage at pinned source](https://github.com/AcademySoftwareFoundation/OpenShadingLanguage/blob/f4457601324f05eeb83890a6f23674696649923b/src/shaders/stdosl.h) · [Terms](https://github.com/AcademySoftwareFoundation/OpenShadingLanguage/blob/f4457601324f05eeb83890a6f23674696649923b/LICENSE.md) (BSD-3-Clause).
