# Compare the sampled triangle area with the painted patch proportion

Method · `method:compare-the-sampled-triangle-area-with-the-painted-patch-proportion`

A densely triangulated region can get too many random samples when every triangle receives the same chance.

- Source: docs/methods-geometry-mesh.md#compare-the-sampled-triangle-area-with-the-painted-patch-proportion
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-geometry-mesh.md#compare-the-sampled-triangle-area-with-the-painted-patch-proportion)

## Decide

Use physical surface area as the baseline selection weight. Document any authored density separately.

## Expected artifact

The count approaches an even split within sampling error. Equal-triangle selection piles up markers in the dense half.

## Check

Triangulate one half of a rectangle with two triangles and the equal-area half with 24. Count samples on each half over a fixed run.

## Failure clue

The count approaches an even split within sampling error.

## Provenance

[Pinned upstream reference](https://github.com/BrunoLevy/geogram/blob/308296914aebc4f023b7e6b063dec71560263ca2/src/lib/geogram/mesh/mesh_sampling.h#L59) · [Upstream terms](https://github.com/BrunoLevy/geogram/blob/308296914aebc4f023b7e6b063dec71560263ca2/LICENSE) (BSD-3-Clause).
