# Clear or preserve the normal-atlas underlay deliberately

Method · `method:clear-or-preserve-the-normal-atlas-underlay-deliberately`

A bake that changes covered faces can leave earlier values in uncovered texels.

- Source: docs/methods-3d-camera.md#clear-or-preserve-the-normal-atlas-underlay-deliberately
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-3d-camera.md#clear-or-preserve-the-normal-atlas-underlay-deliberately)

## Decide

Initialize a fresh atlas or protect a named underlay before the bake. Track coverage separately from encoded normals.

## Expected artifact

Covered texels change in the new footprint. Uncovered texels contain either the intended sentinel or explicit empty data.

## Check

Bake a small patch over a vivid sentinel normal color. Move the UV patch and reopen the atlas.

## Provenance

[Pinned upstream reference](https://github.com/BrunoLevy/geogram/blob/308296914aebc4f023b7e6b063dec71560263ca2/src/lib/geogram/mesh/mesh_baking.h#L58) · [Upstream terms](https://github.com/BrunoLevy/geogram/blob/308296914aebc4f023b7e6b063dec71560263ca2/LICENSE) (BSD-3-Clause).
