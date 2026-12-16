# Check directional color before reusing a viewer splat export

Method · `method:check-directional-color-before-reusing-a-viewer-splat-export`

An export can contain a valid set of splats whose color is constant through a camera move. Flash3D’s checked viewer exporter rotates the geometry and writes only the constant color band. That representation suits a preview even when the edit depends on directional appearance.

- Source: docs/methods-pipeline-packaging.md#check-directional-color-before-reusing-a-viewer-splat-export
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-pipeline-packaging.md#check-directional-color-before-reusing-a-viewer-splat-export)

## Decide

Inspect the exported color fields and verify how a held surface responds to two physical viewing directions. Preserve the full source coefficients and basis if the shot needs directional appearance after placement. Use the viewer copy when constant appearance meets the shot's needs.

## Expected artifact

The fixture reads `0.75` and `0.25` from the full state and `0.5` from both directions after dropping the directional coefficient. If the directionality survives with its peak on the wrong axis, check the basis change. If only the constant fields were exported, use the source state for a directional shot.

## Check

Use one synthetic splat with base color `0.5` and signed directional strength `0.25`. Rotate the setup so the directional axis points along world +Y. Compare opposite Y cameras while holding center, covariance, opacity and exposure. For the comparison copy, keep the constant band and omit the directional coefficient. This local check exercises the representation without running the model. Measure: Read the saved color fields and measure the signed color change between two held viewing directions. Control: Hold geometry, opacity, exposure and base color and exercise only retention of the directional coefficient. Inputs: Source appearance, exported file, receiver's color basis and paired camera directions. | Outcome | Pattern | Next step | | --- | --- | --- | | `directional-color-survives` | The exported fields preserve the coefficient and the contrast agrees with the source under both directions. | Use the checked export for the directional edit. | | `constant-color-only` | The exported fields carry the constant band and the two directions give the same color. | Use the file for constant-color previews and retrieve the source coefficients when the next edit needs directionality. |

## Failure clue

If the directionality survives with its peak on the wrong axis, check the basis change.

## Provenance

[Flash3D pinned geometry and color export](https://github.com/eldar/flash3d/blob/bc1a3fa0b02f765141939a94a22349d0d5f6faf0/misc/visualise_3d.py#L102-L159) · [MIT source terms](https://github.com/eldar/flash3d/blob/bc1a3fa0b02f765141939a94a22349d0d5f6faf0/LICENSE)
