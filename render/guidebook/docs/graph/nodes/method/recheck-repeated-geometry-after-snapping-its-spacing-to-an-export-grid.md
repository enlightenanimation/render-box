# Recheck repeated geometry after snapping its spacing to an export grid

Method · `method:recheck-repeated-geometry-after-snapping-its-spacing-to-an-export-grid`

A repeated layout can drift from its intended endpoint when its pitch is rounded before positions are generated.

- Source: docs/methods-pipeline-packaging.md#recheck-repeated-geometry-after-snapping-its-spacing-to-an-export-grid
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-pipeline-packaging.md#recheck-repeated-geometry-after-snapping-its-spacing-to-an-export-grid)

## Decide

Generate exact instance positions from the editable pitch, then choose the quantization rule for export and validate each feature's shift. Quantize a pitch early only when the design requires that grid-aligned pitch.

## Expected artifact

With round-to-nearest, the fourth center is x = 7 under coordinate snapping and x = 6 under pitch snapping. Save the source positions and both quantized arrays.

## Check

Lay out centers from x = 0 at pitch 2.4 with a 1-unit export grid. Compare snapping the coordinates and snapping the pitch before multiplication.

## Provenance

[gdsfactory/gdsfactory pinned source](https://github.com/gdsfactory/gdsfactory/blob/7407836dd5d872c704fc06f38562a2ffc88049dc/gdsfactory/snap.py) · [Rights](https://github.com/gdsfactory/gdsfactory/blob/7407836dd5d872c704fc06f38562a2ffc88049dc/LICENSE) (MIT)
