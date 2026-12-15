# Compare MuJoCo CPU and GPU (MJWarp/MJX) physics stage by stage

Method · `method:compare-mujoco-cpu-and-gpu-physics-stage-by-stage`

Debug divergence between float64 MuJoCo C and float32 accelerated backends by isolating each forward stage, using normalized tolerances, matching contacts per geom pair regardless of order, and perturbing CPU rollouts to float32 scale.

- Source: https://github.com/google-deepmind/mujoco/blob/241af7b8080906ff837d2e710216ec79b7dcd407/doc/skills/parity/SKILL.md
- First published 2021-08-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/google-deepmind/mujoco)
- Also called: mjwarp vs mujoco, mjx divergence, mujoco parity, sim-to-sim parity

## When to use

A batched GPU rollout disagrees with the CPU reference (missing contacts, force or qacc differences, trajectory drift).

## Decide

Compare one stage at a time on the same state; scale tolerances to the quantity's magnitude and conditioning; treat stiff actuators and ill-conditioned mass matrices as float32-bounded, not bugs.

## Inputs

MJCF model, a set of states/controls, both backends.

## Method

1) Put identical qpos/qvel/ctrl into both. 2) Run forward stage by stage (kinematics, inertia, collision, constraint, acceleration) and diff each output. 3) Match contacts per geom pair, order-insensitive, honouring includemargin filtering. 4) Use normalized error; bound mass-matrix and affine-actuator terms by float32 conditioning. 5) For trajectories, compare against a CPU rollout perturbed at float32 scale to get the noise floor.

## Expected artifact

A per-stage parity report naming the first stage that exceeds tolerance.

## Check

All stages within normalized tolerance; divergence no larger than the float32-perturbed CPU envelope.

## Failure clue

Comparing whole trajectories only (chaos hides the stage); contact lists compared by index.

## Provenance

google-deepmind/mujoco doc/skills/parity/SKILL.md

## Links

- part of [mujoco](../repo/google-deepmind--mujoco.md) (`repo:google-deepmind/mujoco`): method:compare-mujoco-cpu-and-gpu-physics-stage-by-stage summary names 'mujoco'
