---
name: dexgarmentlab
title: DexGarmentLab
description: Fifteen bimanual dexterous garment tasks (2025, PKU) over 2,500 garments in eight categories, with automatic demonstration collection from garment keypoint correspondence.
aliases: garments, dexterous bimanual
systems: dexterous-hand, bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: no SPDX licence detected by GitHub (none) (code); ClothesNet 2500+ garments (research) (assets); auto-generated (data)
---
# DexGarmentLab

## What it measures

Fifteen bimanual dexterous garment tasks (2025, PKU) over 2,500 garments in eight categories, with automatic demonstration collection from garment keypoint correspondence. See the `garmentlab` anatomy, which it extends.

- **Tasks:** 15
- **Success check:** garment particle / keypoint geometric thresholds per task Env_Validation/*.py
- **Observations:** RGB, point cloud, state
- **Actions:** joint
- **Language instructions:** no
- **Demonstrations:** auto-collected hdf5/npz

## Environment

- **Engine:** Isaac Sim 4.5 licence-gated
- **Robots:** bimanual UR10e+ShadowHand
- **Definition files:** Env_StandAlone/*.py, Env_Config/ (garment, robot, camera)
- **Assets come from:** scanned set

`Env_StandAlone/*.py` (one script a task), `Env_Config/` (garment, robot, camera, room classes), `Env_Validation/` (the checks) on Isaac Sim 4.5.

ClothesNet garments (research use); NVIDIA-licensed runtime; no recognised code licence.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). As GarmentLab, with two arms and hands from open Menagerie models.

## Checks

As GarmentLab.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/wayrise/DexGarmentLab
- Paper: arxiv:2505.11032
- Licence of code: no SPDX licence detected by GitHub (none)
- Licence of assets: ClothesNet 2500+ garments (research)
- Licence of data: auto-generated
- Files read: `README`; `(root listing)`

## Not available yet

- Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation (engine, effort M; MuJoCo flexcomp and cable (in MuJoCo 4.1), Newton VBD).
- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).
- No demonstration writer (HDF5 or LeRobot) (exporter, effort S; h5py, lerobot).

What it needs, in one line: Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation; No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
