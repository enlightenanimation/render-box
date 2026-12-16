---
name: dedo
title: DEDO
description: Eight task families (NeurIPS 2021 workshop): HangBag, HangGarment, HangProcCloth, Button, Dress, Hoop, Lasso, Mask, each with several mesh versions, in PyBullet's FEM soft body.
aliases: cloth, bags
systems: cloth-rope-and-thin-shells
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); hand-made + procedural cloth OBJ, in repo (assets); none (data)
---
# DEDO

## What it measures

Eight task families (NeurIPS 2021 workshop): HangBag, HangGarment, HangProcCloth, Button, Dress, Hoop, Lasso, Mask, each with several mesh versions, in PyBullet's FEM soft body. Used for topology-heavy cloth work.

- **Tasks:** 8
- **Success check:** distance of cloth feature vertices to goal region, dedo/envs/deform_env.py get_reward
- **Observations:** RGB or anchor state
- **Actions:** anchor velocities
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** PyBullet (FEM soft body)
- **Robots:** anchors, Franka
- **Definition files:** dedo/envs/deform_env.py + dedo/utils/task_info.py (mesh, anchors, goals)
- **Assets come from:** hand-made

`dedo/envs/deform_env.py` is the Gym class; `dedo/utils/task_info.py` lists, per task, the scene entities, the deformable OBJ, anchor vertices, goal positions and camera. Reward is the distance from named cloth vertices (a loop's rim) to the goal region.

Hand-made and procedural OBJ meshes in the repository; code MIT-style (check `LICENSE`).

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Make each garment or bag as a triangle mesh in Blender, load it as a MuJoCo `flexcomp` from mesh with two anchor bodies, and score rim-vertex distance to the hook in `hidden/verify.py`. Write the MJCF scene in a `sandbox.run` script (robot from the carried robosuite assets or an open Menagerie model), make each object with `cad.build` or Blender and its hulls with `mesh.collision`, prove it settles with `physics.run` and `physics.measure`, drive it with `physics.control`, put the success predicate in `hidden/verify.py`, fork the world for each reset (`world_branch`), then `world_export` and `render ale export`.

## Checks

Scripted anchor trajectories from the repository's demo for HangBag and HangGarment, 50 seeds; success rate within 10 points.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/contactrika/dedo
- Paper: arxiv (NeurIPS 2021 workshop DEDO)
- Licence of code: MIT
- Licence of assets: hand-made + procedural cloth OBJ, in repo
- Licence of data: none
- Files read: `README`; `LICENSE`

## Not available yet

- Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation (engine, effort M; MuJoCo flexcomp and cable (in MuJoCo 4.1), Newton VBD).
- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).

What it needs, in one line: Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation; No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
