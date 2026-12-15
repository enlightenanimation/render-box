# Verify LUT boundary behavior before using it on extended values

Method · `method:verify-lut-boundary-behavior-before-using-it-on-extended-values`

A grade needs an explicit plan for samples outside a lookup table’s domain.

- Source: docs/methods-pipeline-packaging.md#verify-lut-boundary-behavior-before-using-it-on-extended-values
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-pipeline-packaging.md#verify-lut-boundary-behavior-before-using-it-on-extended-values)

## Decide

Declare a lookup table’s input domain and outside-domain behavior. Keep extended-range linear probes separate from the displayed results.

## Expected artifact

Record 0.8 at the interior, then distinguish the chosen 1.0 or 1.2 outcome for the highlight. Verify the result through the named viewer and preserve the original sample.

## Check

Use a toy identity mapping declared on [0,1] and samples 0.8 and 1.2. Compare a holding endpoint, an extended linear treatment, and an accidental clamp imposed before the grade.

## Provenance

[AcademySoftwareFoundation/OpenColorIO at pinned source](https://github.com/AcademySoftwareFoundation/OpenColorIO/blob/22dd9c4faa0d1b7cfb3d64d1a6e9cb454acc6cfd/src/OpenColorIO/ops/lut1d/Lut1DOpData.cpp) · [Terms](https://github.com/AcademySoftwareFoundation/OpenColorIO/blob/22dd9c4faa0d1b7cfb3d64d1a6e9cb454acc6cfd/LICENSE) (BSD-3-Clause).

## Links

- uses [opencolorio](../tool/opencolorio.md) (`tool:opencolorio`): docs/methods-pipeline-packaging.md#verify-lut-boundary-behavior-before-using-it-on-extended-values names OpenColorIO
