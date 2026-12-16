# Model soft bodies, cloth and cables with MuJoCo flex

Method · `method:model-soft-bodies-cloth-and-cables-with-mujoco-flex`

Author 1D rods, 2D cloth/shells and 3D FEM soft bodies with flexcomp/flex (MJCF or MjSpec), tune elasticity and damping, pin or attach them, and pick CPU or MJWarp regimes.

- Source: https://github.com/google-deepmind/mujoco/blob/241af7b8080906ff837d2e710216ec79b7dcd407/doc/skills/deformables/SKILL.md
- First published 2021-08-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/google-deepmind/mujoco)
- Also called: deformable, flexcomp, mujoco cable, mujoco cloth, soft body
- 'soft body' also names, in rank order: `skill:render-box-simulation-study`, `system:soft-bodies-elastic-solids-and-soft-robots`, `method:simulate-meshes-and-gaussian-splats-with-simplicits`

## When to use

A simulation needs ropes, cloth draping, garments, sponges or compliant pads.

## Decide

Pick flex dimension by the object (1D cable, 2D cloth/shell, 3D tetra); migrate removed composite/cable plugins to flexcomp.

## Inputs

Geometry or grid size; material stiffness; attachment points.

## Method

1) Declare a flexcomp of the right dim and resolution. 2) Set elasticity (Young's modulus, Poisson, thickness) and damping; use implicit stiffness integration for stiff material. 3) Pin vertices or attach to bodies. 4) Consider reduced-DOF interpolation for speed. 5) Benchmark CPU vs MJWarp for the vertex count.

## Expected artifact

An MJCF/MjSpec model with deformable elements.

## Check

Stable stepping at the chosen timestep; drape/sag matches expectation; no interpenetration.

## Failure clue

Explosion from explicit integration of stiff material; using removed plugins.

## Provenance

google-deepmind/mujoco doc/skills/deformables/SKILL.md

## Links

- part of [mujoco](../repo/google-deepmind--mujoco.md) (`repo:google-deepmind/mujoco`): method:model-soft-bodies-cloth-and-cables-with-mujoco-flex provenance names 'google deepmind mujoco'
- uses [mjcf](../format/mjcf.md) (`format:mjcf`): method:model-soft-bodies-cloth-and-cables-with-mujoco-flex summary names 'mjcf'
