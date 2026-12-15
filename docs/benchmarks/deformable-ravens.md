---
name: deformable-ravens
title: Deformable Ravens
description: Twelve tasks (ICRA 2021) adding cables, fabric and bags to Ravens: cable-ring, cable-shape, cloth-flat, cloth-cover, bag-alone-open, bag-items, bag-color-goal and others, with a UR5 suction arm and top-down pick-and-place actions.
aliases: cloth, rope, bags
systems: cloth-rope-and-thin-shells
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); procedural beads/cloth + Google assets (assets); scripted demos (data)
---
# Deformable Ravens

## What it measures

Twelve tasks (ICRA 2021) adding cables, fabric and bags to Ravens: cable-ring, cable-shape, cloth-flat, cloth-cover, bag-alone-open, bag-items, bag-color-goal and others, with a UR5 suction arm and top-down pick-and-place actions.

- **Tasks:** 12
- **Success check:** zone coverage / bead-in-zone fraction, ravens/tasks/*.py
- **Observations:** top-down RGB-D heightmap
- **Actions:** pick-place poses
- **Language instructions:** no
- **Demonstrations:** scripted oracle

## Environment

- **Engine:** PyBullet
- **Robots:** UR5 suction
- **Definition files:** ravens/tasks/{cable,cloth,bag}.py Task subclasses
- **Assets come from:** procedural

Task classes under `ravens/tasks/` (cable, cloth, bag) define `reset` (random poses), an oracle and a metric: fraction of beads inside a target zone, cloth coverage of a zone, or items inside the bag's convex hull. Cables and bag rims are bead chains; fabric is PyBullet soft body.

Procedural beads and cloth; Google Ravens assets, Apache-2.0.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Bead chains are rigid bodies with ball joints, which MuJoCo runs as-is; cloth and bags are a `flexcomp`. Top-down RGB-D comes from `physics.control` frames. Write the MJCF scene in a `sandbox.run` script (robot from the carried robosuite assets or an open Menagerie model), make each object with `cad.build` or Blender and its hulls with `mesh.collision`, prove it settles with `physics.run` and `physics.measure`, drive it with `physics.control`, put the success predicate in `hidden/verify.py`, fork the world for each reset (`world_branch`), then `world_export` and `render ale export`.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/deformable-ravens/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Re-run the scripted oracle on 100 episodes a task and compare the zone-coverage metric; within 10 points.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/DanielTakeshi/deformable-ravens
- Paper: arxiv:2012.03385
- Licence of code: Apache-2.0
- Licence of assets: procedural beads/cloth + Google assets
- Licence of data: scripted demos
- Files read: `README`; `LICENSE`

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
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
