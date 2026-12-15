# Preserve extinction when subdividing a deep fog sample

Method · `method:preserve-extinction-when-subdividing-a-deep-fog-sample`

Opacity is cumulative along a ray. Subdividing a homogeneous volume requires proportional optical depth.

- Source: docs/methods-compositing-vfx.md#preserve-extinction-when-subdividing-a-deep-fog-sample
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-compositing-vfx.md#preserve-extinction-when-subdividing-a-deep-fog-sample)

## Decide

Allocate transmittance by fractional path length. Carry premultiplied color under the same homogeneous-density assumption and partition when that assumption fails.

## Expected artifact

Recomposition recovers 0.75. Print the naive result beside it so that matching visible depth endpoints alone cannot pass.

## Check

Split a sample with alpha 0.75 at its midpoint. Compare the composed halves with a simple division of alpha.

## Provenance

[Pinned upstream reference](https://github.com/AcademySoftwareFoundation/OpenEXR/blob/56ad82230525d0e47ba4e89ac1ec9864359c620f/website/InterpretingDeepPixels.rst#L424) · [Upstream terms](https://github.com/AcademySoftwareFoundation/OpenEXR/blob/56ad82230525d0e47ba4e89ac1ec9864359c620f/LICENSE.md) (BSD-3-Clause).

## Links

- uses [openexr](../tool/openexr.md) (`tool:openexr`): docs/methods-compositing-vfx.md#preserve-extinction-when-subdividing-a-deep-fog-sample names openexr
