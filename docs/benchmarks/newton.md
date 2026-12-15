---
name: newton
title: Newton
description: The Warp-based engine Isaac Lab now targets, with a MuJoCo Warp solver.
aliases: 
systems: humanoid, quadruped-and-legged-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, reinforcement-learning-policy
licence: Apache-2.0 (code); per asset (assets); none (data)
---
# Newton

## What it measures

The Warp-based engine Isaac Lab now targets, with a MuJoCo Warp solver. Apache-2.0; 6,121 stars. Newton 1.8.0 is already in Render Box's GPU set for `particles.batch`.

- **Tasks:** unclear
- **Success check:** example scripts
- **Observations:** state
- **Actions:** continuous
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Newton on Warp (MuJoCo Warp solver among others)
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** G1, H1, ANYmal, Go2
- **Definition files:** Python ModelBuilder; imports MJCF, URDF, USD
- **Assets come from:** imported

`ModelBuilder` in Python; imports MJCF, URDF and USD.

Imported.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*.

1. Our MJCF is a Newton input as it stands.
2. No operation exposes Newton's rigid solver or a script on GPU.

## Checks

Newton's MuJoCo solver and `physics.batch` agree on the same MJCF within float32 tolerance.

## Sources

- Code: https://github.com/newton-physics/newton
- Licence of code: Apache-2.0
- Licence of assets: per asset
- Licence of data: none
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).

What it needs, in one line: GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU; Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
