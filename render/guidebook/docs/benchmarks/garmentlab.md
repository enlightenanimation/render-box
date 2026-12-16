---
name: garmentlab
title: GarmentLab
description: Twenty garment tasks (NeurIPS 2024, PKU) covering fold, hang, fling, dress and garment-object interaction with arms, hands and a mobile base, on Isaac Sim's particle cloth and FEM.
aliases: garments
systems: dexterous-hand
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: no SPDX licence detected by GitHub (none) (code); ClothesNet garments (research), ShapeNet/YCB objects (assets); teleop demos (data)
---
# GarmentLab

## What it measures

Twenty garment tasks (NeurIPS 2024, PKU) covering fold, hang, fling, dress and garment-object interaction with arms, hands and a mobile base, on Isaac Sim's particle cloth and FEM. DexGarmentLab (2025) adds 15 bimanual dexterous tasks and automatic data collection.

- **Tasks:** 20
- **Success check:** per-task geometric check on particle positions (fold coverage, hang height)
- **Observations:** RGB-D, point cloud
- **Actions:** joint / ee
- **Language instructions:** no
- **Demonstrations:** some teleop

## Environment

- **Engine:** Isaac Sim (PhysX FEM/PBD particles) licence-gated
- **Robots:** Franka, UR5, ShadowHand, Ridgeback
- **Definition files:** Env/ + Assets/ USD; task python under Env/env/
- **Assets come from:** scanned set

Python standalone scripts per task under `Env/` that compose garment, robot and camera config objects and load USD assets from `Assets/`; success is a geometric test on cloth particle positions. DexGarmentLab: `Env_StandAlone/*.py`, `Env_Config/`, `Env_Validation/`.

Garments from ClothesNet (research use), objects from ShapeNet and YCB; runtime is Isaac Sim (NVIDIA licence). Neither repository has a recognised licence.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Make garments ourselves as sewn panels in Blender (cloth modifier to drape), export triangle meshes, and load them as MuJoCo flex with a Franka from the carried assets. Verifier: folded-area ratio and keypoint distances from vertex positions.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/garmentlab/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

A scripted fold on five garment categories, 20 resets each; compare folded-area ratio to the paper's oracle.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/GarmentLab/GarmentLab
- Paper: arxiv:2411.01200
- Licence of code: no SPDX licence detected by GitHub (none)
- Licence of assets: ClothesNet garments (research), ShapeNet/YCB objects
- Licence of data: teleop demos
- Files read: `README`; `(root listing)`

## Not available yet

- Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation (engine, effort M; MuJoCo flexcomp and cable (in MuJoCo 4.1), Newton VBD).
- No open garment set: ClothesNet is research-only (asset source, effort M; GarmentCode (procedural sewing patterns), Blender cloth).
- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).

What it needs, in one line: deformable or fluid solver coupled to the robot in one world

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
