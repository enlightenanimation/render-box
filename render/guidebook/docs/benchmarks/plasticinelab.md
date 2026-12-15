---
name: plasticinelab
title: PlasticineLab
description: Ten differentiable soft-body tasks (ICLR 2021), five variants each: Move, TripleMove, Torus, Rope, Writer, Pinch, RollingPin, Chopsticks, Assembly, Table.
aliases: elastoplastic
systems: soft-bodies-elastic-solids-and-soft-robots
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: no SPDX licence detected by GitHub (none) (code); procedural SDF shapes in YAML (assets); none (data)
---
# PlasticineLab

## What it measures

Ten differentiable soft-body tasks (ICLR 2021), five variants each: Move, TripleMove, Torus, Rope, Writer, Pinch, RollingPin, Chopsticks, Assembly, Table. Rigid primitives press, cut and carry elastoplastic material simulated with MLS-MPM in Taichi.

- **Tasks:** 10
- **Success check:** soft IoU between final mass grid and target grid, plb/engine/losses.py
- **Observations:** particle positions
- **Actions:** primitive velocities
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Taichi (DiffTaichi MLS-MPM, differentiable)
- **Robots:** rigid primitive manipulators
- **Definition files:** plb/envs/assets/*.yml (SHAPES, PRIMITIVES, ENV loss, VARIANTS) + plb/envs/env.py
- **Assets come from:** procedural

One YAML a task in `plb/envs/` (for example `plb/envs/assembly.yml`): `SHAPES` (boxes and spheres of particles), `PRIMITIVES` (rigid manipulators with action limits), `ENV` loss weights and `VARIANTS`. Targets are saved mass grids `plb/envs/assets/<Task>3D-v<n>.npy`. `plb/envs/env.py` is the Gym class; the score is soft IoU between the final and target grid plus SDF and contact terms in `plb/engine/losses/loss.py`.

Procedural shapes only. Repository has no licence file GitHub recognises; treat the code as unlicensed and rebuild from the paper.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Nothing in Render Box moves plasticine with a tool today. The task statement, target grid and IoU verifier can be written now (`sandbox.run` builds the target occupancy grid; `hidden/verify.py` computes IoU from particle positions), but the rollout needs an MPM solver with moving rigid colliders.

## Checks

Run the paper's gradient-based trajectory optimiser and its reported IoU per task on the ten default variants; within 0.05 IoU counts as the same.

Read through `gh api` on 13 Dec 2026; nothing was run.

### Prove it, step by step

1. What can be proved today is the geometry and the files: `physics.run` with `measures` penetration, energy, limits and speed on every scene you made, and the package's own verifier scoring the empty submission 0 and its oracle 1 (`render ale lint` after `render ale export`).
2. Equivalence with the original cannot be claimed: its engine is not carried and no equivalent task runs the same dynamics. Say so in the task's notes.

## Sources

- Code: https://github.com/hzaskywalker/PlasticineLab
- Paper: arxiv:2104.03311
- Licence of code: no SPDX licence detected by GitHub (none)
- Licence of assets: procedural SDF shapes in YAML
- Licence of data: none
- Files read: `README`; `(root listing)`

## Not available yet

- particles.batch takes no caller scene and has no coupling to a robot: pouring, scooping, plasticine (engine, effort L; Newton MPM, Genesis, Taichi MPM).
- No differentiable simulation path: gradients of the score with respect to actions (engine, effort L; Taichi, Warp, Genesis).

What it needs, in one line: particles.batch takes no caller scene and has no coupling to a robot: pouring, scooping, plasticine; No differentiable simulation path: gradients of the score with respect to actions

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
