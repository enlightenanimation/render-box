---
name: phc-smplolympics
title: PHC and SMPLOlympics
description: Tracking all of AMASS with one controller, and ten sports for an SMPL humanoid.
aliases: phc smplolympics, physics-based humanoid animation
systems: humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, reinforcement-learning-policy
licence: BSD-3-Clause-Clear (code); SMPL body model (licence-gated, non-commercial) (assets); AMASS (licence-gated) (data)
---
# PHC and SMPLOlympics

## What it measures

Tracking all of AMASS with one controller, and ten sports for an SMPL humanoid. Code BSD-3-Clause-Clear on Isaac Gym.

- **Tasks:** 10
- **Success check:** PHC: tracking success rate on AMASS; SMPLOlympics: sport scores (jump distance, goals, hits)
- **Observations:** state
- **Actions:** PD targets
- **Language instructions:** no
- **Demonstrations:** AMASS

## Environment

- **Engine:** Isaac Gym
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** SMPL humanoid
- **Definition files:** Isaac Gym task classes; SMPL robots generated per body shape
- **Assets come from:** generated from SMPL

Isaac Gym tasks; a body generated from SMPL shape parameters.

SMPL (non-commercial) and AMASS (gated).

## Build it in Render Box

Verdict: **blocked**. `blocked`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks only*.

1. Blocked by SMPL and AMASS licences for the native form.
2. Equivalent: an open humanoid with open clips, as `deepmimic`; sports as scored tasks (jump length, ball in goal).

## Checks

Not provable against the original without the gated data.

## Sources

- Code: https://github.com/ZhengyiLuo/PHC
- Paper: https://arxiv.org/abs/2407.00187
- Licence of code: BSD-3-Clause-Clear
- Licence of assets: SMPL body model (licence-gated, non-commercial)
- Licence of data: AMASS (licence-gated)
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Open reference motions retargeted to robot bodies; AMASS, SMPL and LAFAN1 are gated or non-commercial (asset source, M).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).

What it needs, in one line: Open reference motions retargeted to robot bodies; AMASS, SMPL and LAFAN1 are gated or non-commercial; Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
24. Reference-motion set and retargeting for tracking tasks (open motion capture retargeted to the robot set), with a ... (asset set, effort M)
