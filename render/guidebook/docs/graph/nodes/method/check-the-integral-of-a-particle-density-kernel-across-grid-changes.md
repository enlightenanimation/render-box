# Check the integral of a particle density kernel across grid changes

Method · `method:check-the-integral-of-a-particle-density-kernel-across-grid-changes`

The brightest voxel from a deposited particle can change as the grid becomes finer even when the represented particle weight remains constant.

- Source: docs/methods-simulation-physics.md#check-the-integral-of-a-particle-density-kernel-across-grid-changes
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-simulation-physics.md#check-the-integral-of-a-particle-density-kernel-across-grid-changes)

## Decide

Keep a physical kernel width and total weight per particle. On each output grid, integrate the sampled density with its cell-volume measure. Account for truncated support near finite boundaries.

## Expected artifact

Changing spacing can change the peak. The integrated interior weight stays within the declared discretization tolerance, and boundary losses are measured or explicitly renormalized as the modeling choice requires.

## Check

Deposit one synthetic weighted point on two grids with different spacings and compare the integrated values with the brightest sampled voxel. Repeat with the source placed near an open boundary.

## Failure clue

Deposit one synthetic weighted point on two grids with different spacings and compare the integrated values with the brightest sampled voxel.

## Provenance

[Pinned upstream reference](https://github.com/glotzerlab/freud/blob/bcaab493b64a1c3dd0d5ee06d0af74d5026422eb/freud/density.py#L186) · [Upstream terms](https://github.com/glotzerlab/freud/blob/bcaab493b64a1c3dd0d5ee06d0af74d5026422eb/LICENSE) (BSD-3-Clause).
