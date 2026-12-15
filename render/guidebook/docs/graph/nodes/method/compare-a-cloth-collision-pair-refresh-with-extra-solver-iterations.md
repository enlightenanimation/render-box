# Compare a cloth collision-pair refresh with extra solver iterations

Method · `method:compare-a-cloth-collision-pair-refresh-with-extra-solver-iterations`

Additional solver iterations can refine known contacts and still miss a newly adjacent pair.

- Source: docs/methods-simulation-physics.md#compare-a-cloth-collision-pair-refresh-with-extra-solver-iterations
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-simulation-physics.md#compare-a-cloth-collision-pair-refresh-with-extra-solver-iterations)

## Decide

Test refresh cadence independently from the solve budget, using a fast change in which pieces touch.

## Expected artifact

The refreshed run finds the new pair at its observed time. Repeating a solve without that pair does not produce the missing contact.

## Check

Move two fabric strips from separated to overlapping within one frame. Compare repeated solves with an unchanged candidate list and a refreshed candidate list.

## Failure clue

Repeating a solve without that pair does not produce the missing contact.

## Provenance

[Pinned upstream reference](https://github.com/NVIDIA-Omniverse/PhysX/blob/f87feb8a733d81fe168e427656bdcc11be104187/physx/include/PxDeformableSurface.h#L96) · [Upstream terms](https://github.com/NVIDIA-Omniverse/PhysX/blob/f87feb8a733d81fe168e427656bdcc11be104187/LICENSE.md) (BSD-3-Clause).
