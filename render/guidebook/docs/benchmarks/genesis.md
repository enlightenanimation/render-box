---
name: genesis
title: Genesis locomotion and manipulation examples
description: A simulator with Go2, Franka and drone example environments.
aliases: genesis
systems: quadruped-and-legged-robot, drone-and-aerial-vehicle
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, reinforcement-learning-policy
licence: Apache-2.0 (code); per asset (assets); none (data)
---
# Genesis locomotion and manipulation examples

## What it measures

A simulator with Go2, Franka and drone example environments. Apache-2.0; 30,425 stars.

- **Tasks:** unclear
- **Success check:** reward terms in example envs
- **Observations:** state, cameras
- **Actions:** continuous
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Genesis
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** Go2, Franka, drone
- **Definition files:** Python scene API; examples/locomotion/go2_env.py style env classes
- **Assets come from:** procedural and imported

Python scene API and example env classes.

Imported MJCF and URDF.

## Build it in Render Box

Verdict: **needs an engine**. `needs an engine`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. Its example tasks are legged_gym's and gym-pybullet-drones' tasks: produce those.
2. Native loading needs Genesis in the image.

## Checks

Per the suites it mirrors.

## Sources

- Code: https://github.com/Genesis-Embodied-AI/genesis-world
- Licence of code: Apache-2.0
- Licence of assets: per asset
- Licence of data: none
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
