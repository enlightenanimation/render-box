---
name: mujoco-mpc
title: MuJoCo MPC task set
description: Tasks for predictive control (humanoid stand and walk, quadruped, hand cube, ALOHA, Cassie) defined as cost residuals.
aliases: mujoco mpc
systems: dexterous-hand, bimanual-and-mobile-manipulator, humanoid, quadruped-and-legged-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, reinforcement-learning-policy
licence: Apache-2.0 (code); Menagerie models (assets); none (data)
---
# MuJoCo MPC task set

## What it measures

Tasks for predictive control (humanoid stand and walk, quadruped, hand cube, ALOHA, Cassie) defined as cost residuals. Apache-2.0; 1,794 stars.

- **Tasks:** unclear
- **Success check:** cost residuals reach zero; a task is solved when its cost terms fall under thresholds
- **Observations:** full state
- **Actions:** planned controls
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** MuJoCo
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** humanoid, quadruped, Panda, ALOHA, Shadow hand, Cassie, Op3
- **Definition files:** a task = MJCF with custom sensors naming residual terms and weights + a C++ Residual function
- **Assets come from:** hand-made

An MJCF whose custom `sensor` elements name residual terms, norms and weights, plus a C++ `Residual` function.

Menagerie models.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*.

1. Write the MJCF with the task's sensors (plain XML, checked by `physics.run`).
2. Write the residual as Python for the verifier; MJPC itself (C++) is not in the image.
3. Score: cost terms under thresholds at the end of a rollout.

## Checks

MJPC loads our task XML; its planner drives the cost to the same level as on the original.

## Sources

- Code: https://github.com/google-deepmind/mujoco_mpc
- Paper: https://arxiv.org/abs/2212.00541
- Licence of code: Apache-2.0
- Licence of assets: Menagerie models
- Licence of data: none
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie) (asset source, S).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).

What it needs, in one line: Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie); Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
