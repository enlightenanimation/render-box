---
name: daxbench
title: DaXBench
description: Nine deformable tasks (ICLR 2023, NUS) across liquid (pour water, pour soup), rope (push, whip) and cloth (fold, unfold, fold T-shirt), written in JAX so thousands of worlds and their gradients run on one GPU.
aliases: cloth, rope, liquid
systems: cloth-rope-and-thin-shells, liquids
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: Apache-2.0 (code); procedural (assets); none (data)
---
# DaXBench

## What it measures

Nine deformable tasks (ICLR 2023, NUS) across liquid (pour water, pour soup), rope (push, whip) and cloth (fold, unfold, fold T-shirt), written in JAX so thousands of worlds and their gradients run on one GPU.

- **Tasks:** 9
- **Success check:** per-task particle metric (IoU to goal) in daxbench/core/envs/*
- **Observations:** particle state, RGB
- **Actions:** pick-place / push primitives
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** JAX (own MPM + mass-spring cloth, differentiable, batched)
- **Robots:** end-effector primitives
- **Definition files:** daxbench/core/envs/<task>_env.py dataclass confs
- **Assets come from:** procedural

Each task is a class in `daxbench/core/envs/` with a dataclass config (particle counts, primitive size, goal); MPM and mass-spring cloth engines sit in `daxbench/core/engine/`. Reset samples a start shape; the reward is IoU or distance of particles to a goal set. Actions are high-level pick-and-place or push segments.

Procedural. Code MIT.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). As SoftGym: rope and cloth as MuJoCo cable and flex in MJCF with `physics.run`; liquids blocked on a coupled particle solver. Batching would use `physics.batch` only if MuJoCo Warp steps flex, which is unverified.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/daxbench/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Compare a scripted pick-and-place folding policy's goal IoU on 100 seeds per cloth task; within 0.05 counts as the same.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/AdaCompNUS/DaXBench
- Paper: arxiv:2210.13066
- Licence of code: Apache-2.0
- Licence of assets: procedural
- Licence of data: none
- Files read: `README`; `LICENSE`

## Not available yet

- Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation (engine, effort M; MuJoCo flexcomp and cable (in MuJoCo 4.1), Newton VBD).
- particles.batch takes no caller scene and has no coupling to a robot: pouring, scooping, plasticine (engine, effort L; Newton MPM, Genesis, Taichi MPM).
- Closed-loop rollouts at scale: physics.batch holds ctrl constant for the whole run (scale, effort M; mujoco.rollout threads, MuJoCo Warp).

What it needs, in one line: Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation; particles.batch takes no caller scene and has no coupling to a robot: pouring, scooping, plasticine

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
