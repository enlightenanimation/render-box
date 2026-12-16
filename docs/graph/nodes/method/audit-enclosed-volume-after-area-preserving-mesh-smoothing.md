# Audit enclosed volume after area-preserving mesh smoothing

Method · `method:audit-enclosed-volume-after-area-preserving-mesh-smoothing`

A smoothed shell can retain its topology and silhouette while it contracts. A science or fabrication illustration can silently change scale.

- Source: docs/methods-geometry-mesh.md#audit-enclosed-volume-after-area-preserving-mesh-smoothing
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-geometry-mesh.md#audit-enclosed-volume-after-area-preserving-mesh-smoothing)

## Decide

For a closed oriented mesh, record enclosed volume and a feature scale before smoothing. If volume is a required invariant, choose an algorithm or an explicit volume correction and verify local shape separately.

## Expected artifact

The intended variant stays within the authored volume tolerance. The area-rescaled control passes an area comparison but need not pass volume. Check local extents alongside both totals.

## Check

Smooth a closed toy shell with a fixed set of local perturbations. Compare area rescaling with a volume-preserving variant over the same number of iterations.

## Failure clue

The area-rescaled control passes an area comparison but need not pass volume.

## Provenance

[Pinned upstream reference](https://github.com/pmp-library/pmp-library/blob/6221d8f531a9b32893a4f4079c96702471334503/src/pmp/algorithms/smoothing.cpp#L100) · [Upstream terms](https://github.com/pmp-library/pmp-library/blob/6221d8f531a9b32893a4f4079c96702471334503/LICENSE.txt) (MIT).
