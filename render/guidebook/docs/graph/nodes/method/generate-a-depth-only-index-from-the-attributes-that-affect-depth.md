# Generate a depth-only index from the attributes that affect depth

Method · `method:generate-a-depth-only-index-from-the-attributes-that-affect-depth`

Two render vertices can share their rest position while producing different positions or coverage in a shadow pass.

- Source: docs/methods-compositing-vfx.md#generate-a-depth-only-index-from-the-attributes-that-affect-depth
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-compositing-vfx.md#generate-a-depth-only-index-from-the-attributes-that-affect-depth)

## Decide

Build a separate depth index only over attributes that leave generated depth and coverage equal. Retain skin weights and cutout inputs when those affect either.

## Expected artifact

The opaque unskinned seam can share its depth vertex. The bent control must preserve both deformed edges. Compare decoded coverage and depth independently.

## Check

Use a textured toy ribbon with a UV seam and another with two differently skinned vertices sharing a rest position. Compare full indexing with rest-position-only reuse in two bent poses.

## Failure clue

Use a textured toy ribbon with a UV seam and another with two differently skinned vertices sharing a rest position. The bent control must preserve both deformed edges.

## Provenance

[zeux/meshoptimizer at pinned source](https://github.com/zeux/meshoptimizer/blob/1d4aaa284a6c99f9df672cb4f1883df59d95c0cc/README.md) · [Terms](https://github.com/zeux/meshoptimizer/blob/1d4aaa284a6c99f9df672cb4f1883df59d95c0cc/LICENSE.md) (MIT).

## Links

- uses [meshoptimizer](../tool/meshoptimizer.md) (`tool:meshoptimizer`): docs/methods-compositing-vfx.md#generate-a-depth-only-index-from-the-attributes-that-affect-depth names meshoptimizer
