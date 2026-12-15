---
name: softgym
title: SoftGym
description: Ten deformable tasks (2020, CMU) in three groups: rope (straighten, configuration), cloth (flatten, fold, drop, fold-crumpled) and fluid (pour water, pass water, transport).
aliases: cloth, rope, fluid
systems: cloth-rope-and-thin-shells, soft-bodies-elastic-solids-and-soft-robots, liquids
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: BSD-3-Clause (code); procedural particle grids, no meshes (assets); none (data)
---
# SoftGym

## What it measures

Ten deformable tasks (2020, CMU) in three groups: rope (straighten, configuration), cloth (flatten, fold, drop, fold-crumpled) and fluid (pour water, pass water, transport). Actions are abstract pickers or a Sawyer or Franka arm. It is still the reference suite for cloth and liquid manipulation papers.

- **Tasks:** 10
- **Success check:** particle-based metric per task (covered area, fluid fraction in cup, rope straightness) in softgym/envs/*_env.py compute_reward
- **Observations:** particle state or RGB
- **Actions:** picker xyz+grip, or arm
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** NVIDIA FleX (PyFleX), closed-source binary core
- **Robots:** Sawyer, Franka, pickers
- **Definition files:** softgym/envs/{cloth_fold,pour_water,rope_flatten,...}.py subclasses of FlexEnv; scene made by C++ PyFleX scene ids
- **Assets come from:** procedural

`softgym/registered_env.py` maps names to classes and default arguments. Each task is a class in `softgym/envs/` (`cloth_flatten.py`, `cloth_fold.py`, `pour_water.py`, `rope_flatten.py`) over `flex_env.py`. A class holds `generate_env_variation` (the reset distribution, cached as pickled particle states), `compute_reward` and `_get_info` (normalised performance from particle positions: covered area, fraction of water in the target glass, endpoint distance). The scene itself is built by a C++ PyFleX scene id with a parameter vector, not a file.

All procedural: particle grids for cloth, particle blocks for water, capsule chains for rope. No meshes or data. The solver is NVIDIA FleX, a closed binary with its own licence; repo code is BSD-3.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Rope and cloth: write MJCF with a `cable` composite or a `flexcomp` grid and picker bodies, run it with `physics.run` on CPU, and score covered area or endpoint distance from saved vertex positions in `hidden/verify.py`. Write the MJCF scene in a `sandbox.run` script (robot from the carried robosuite assets or an open Menagerie model), make each object with `cad.build` or Blender and its hulls with `mesh.collision`, prove it settles with `physics.run` and `physics.measure`, drive it with `physics.control`, put the success predicate in `hidden/verify.py`, fork the world for each reset (`world_branch`), then `world_export` and `render ale export`. Fluid tasks: `particles.batch` can pour a block of water over a plane but cannot hold a moving glass, so they cannot be made today.

## Checks

Reproduce the paper's oracle heuristics (pick farthest corners and pull for flatten) on 100 reset states a task and compare normalised performance; within 0.05 counts as the same. FleX and MuJoCo flex differ in cloth stiffness, so match by the oracle's score, not by trajectories.

Read through `gh api` on 13 Dec 2026; nothing was run.

### Prove it, step by step

1. What can be proved today is the geometry and the files: `physics.run` with `measures` penetration, energy, limits and speed on every scene you made, and the package's own verifier scoring the empty submission 0 and its oracle 1 (`render ale lint` after `render ale export`).
2. Equivalence with the original cannot be claimed: its engine is not carried and no equivalent task runs the same dynamics. Say so in the task's notes.

## Sources

- Code: https://github.com/Xingyu-Lin/softgym
- Paper: arxiv:2011.07215
- Licence of code: BSD-3-Clause
- Licence of assets: procedural particle grids, no meshes
- Licence of data: none
- Files read: `README`; `LICENSE.txt`

## Not available yet

- Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation (engine, effort M; MuJoCo flexcomp and cable (in MuJoCo 4.1), Newton VBD).
- particles.batch takes no caller scene and has no coupling to a robot: pouring, scooping, plasticine (engine, effort L; Newton MPM, Genesis, Taichi MPM).
- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).
- Pickers attach and release particles; no weld or equality switch in a physics.control session (engine, effort S; MuJoCo equality constraints toggled per step).

What it needs, in one line: Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation; particles.batch takes no caller scene and has no coupling to a robot: pouring, scooping, plasticine

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
