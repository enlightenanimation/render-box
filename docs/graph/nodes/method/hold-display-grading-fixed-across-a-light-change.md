# Hold display grading fixed across a light change

Method · `method:hold-display-grading-fixed-across-a-light-change`

Keep display grading fixed when a shot comparison needs to reveal a real light change.

- Source: docs/methods-lighting-shading.md#hold-display-grading-fixed-across-a-light-change
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-lighting-shading.md#hold-display-grading-fixed-across-a-light-change)

## Decide

When a story beat depends on a deliberate light change, compare shots with a common scene-linear reference and display transform. Use a reference patch to diagnose a transfer error separately from the intended new lighting.

## Expected artifact

Measure the before-display patch ratio and inspect decoded cut frames. The intended patch changes by the declared factor while the neutral swatch remains consistent. Save the linear samples and grading configuration, and document any clipping at the delivery transform.

## Check

Make two shots of the same toy set. Keep a calibrated gray swatch in both and double only one illuminated patch’s scene-linear value. Compare a common transform with per-shot automatic exposure fit.

## Failure clue

Save the linear samples and grading configuration, and document any clipping at the delivery transform.

## Provenance

[AcademySoftwareFoundation/OpenColorIO at pinned source](https://github.com/AcademySoftwareFoundation/OpenColorIO/blob/22dd9c4faa0d1b7cfb3d64d1a6e9cb454acc6cfd/src/OpenColorIO/ops/exposurecontrast/ExposureContrastOpCPU.cpp) · [Terms](https://github.com/AcademySoftwareFoundation/OpenColorIO/blob/22dd9c4faa0d1b7cfb3d64d1a6e9cb454acc6cfd/LICENSE) (BSD-3-Clause).

## Links

- uses [opencolorio](../tool/opencolorio.md) (`tool:opencolorio`): docs/methods-lighting-shading.md#hold-display-grading-fixed-across-a-light-change names OpenColorIO
