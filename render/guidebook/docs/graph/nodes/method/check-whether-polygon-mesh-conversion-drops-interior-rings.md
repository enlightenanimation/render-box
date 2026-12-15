# Check whether polygon mesh conversion drops interior rings

Method · `method:check-whether-polygon-mesh-conversion-drops-interior-rings`

Some polygon-to-mesh conversion paths only carry exterior rings.

- Source: docs/methods-geometry-mesh.md#check-whether-polygon-mesh-conversion-drops-interior-rings
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-geometry-mesh.md#check-whether-polygon-mesh-conversion-drops-interior-rings)

## Decide

Check the conversion's treatment of holes before accepting region weights. Use explicit subtraction or a supported hole-aware route when the interior is excluded.

## Expected artifact

The exported excluded region has zero interior weight. The exterior-only rival is pulled toward the high inner values.

## Check

Use a square surrounding an inner square with a much higher field value. Compare an exterior-only average to an audited region average.

## Provenance

[Pinned upstream reference](https://github.com/pangeo-data/xESMF/blob/94bd7abb02dc1984b9bcae8f13ae19e5258d9fd0/xesmf/frontend.py#L663) · [Upstream terms](https://github.com/pangeo-data/xESMF/blob/94bd7abb02dc1984b9bcae8f13ae19e5258d9fd0/LICENSE) (MIT).
