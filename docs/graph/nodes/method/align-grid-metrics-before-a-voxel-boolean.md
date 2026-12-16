# Align grid metrics before a voxel boolean

Method · `method:align-grid-metrics-before-a-voxel-boolean`

Two index-aligned sparse fields can be shifted or differently scaled in world space and describe different boolean operands.

- Source: docs/methods-geometry-mesh.md#align-grid-metrics-before-a-voxel-boolean
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-geometry-mesh.md#align-grid-metrics-before-a-voxel-boolean)

## Decide

Pick the output grid and map both inputs into its world coordinate convention before forming a level-set union or difference. Rebuild valid distances if the subsequent stage needs them.

## Expected artifact

Read both world centers and the union extent along their separation axis. The invalid union collapses two operands into one while the aligned union spans both centers.

## Check

Use two identical sphere arrays with different world origins. Compare a union using shared raw indices with one using a common world grid.

## Failure clue

Use two identical sphere arrays with different world origins.

## Provenance

[Pinned academysoftwarefoundation/openvdb source](https://github.com/academysoftwarefoundation/openvdb/blob/f28614d90ce02736865e5db1da10b931f78e67a3/openvdb/openvdb/tools/Composite.h) · [Terms](https://github.com/academysoftwarefoundation/openvdb/blob/f28614d90ce02736865e5db1da10b931f78e67a3/LICENSE) (Apache-2.0).
