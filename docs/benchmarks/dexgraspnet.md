---
name: dexgraspnet
title: DexGraspNet / grasp benchmarks
description: 1.32 million Shadow Hand grasps on 5,355 objects (ICRA 2023), each validated in Isaac Gym by shaking in six directions; version 2 adds cluttered scenes.
aliases: dexgraspnet, dexterous grasp synthesis
systems: fixed-base-arm-and-gripper, dexterous-hand
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: no SPDX licence detected by GitHub (none) (code); 5355 objects from ShapeNet, Mesh etc. (assets); see repo (data)
---
# DexGraspNet / grasp benchmarks

## What it measures

1.32 million Shadow Hand grasps on 5,355 objects (ICRA 2023), each validated in Isaac Gym by shaking in six directions; version 2 adds cluttered scenes. The base of most dexterous grasp learning.

- **Success check:** see owning thread's line
- **Observations:** RGB and/or state
- **Actions:** joint or ee
- **Language instructions:** no
- **Demonstrations:** see repo

## Environment

- **Engine:** Isaac Gym validation (licence-gated)
- **Robots:** Shadow Hand
- **Definition files:** see owning thread's line
- **Assets come from:** scanned set

Object meshes with convex decompositions, grasp records (hand pose and joint angles as arrays), `grasp_generation/` (differentiable force-closure optimisation) and a validation script.

Objects from ShapeNet and other sets under their terms; code MIT; validation on Isaac Gym (NVIDIA licence).

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). The validation is something Render Box does well today: put the hand pose and object in MJCF (`mesh.collision` for the object), run six gravity directions as rows of one `physics.batch`, and read displacement with `physics.measure`. Objects can be made with `cad.build` or Blender for a clean licence.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/dexgraspnet/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Validate 1,000 released grasps in MuJoCo and compare pass rate with their Isaac Gym labels; agreement above 90 percent.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/PKU-EPIC/DexGraspNet
- Paper: arxiv:2210.02697
- Licence of code: no SPDX licence detected by GitHub (none)
- Licence of assets: 5355 objects from ShapeNet, Mesh etc.
- Licence of data: see repo
- Files read: `README`; `(root listing)`

## Not available yet

- No dexterous-hand grasp sampler or grasp-quality check as an operation (verifier, effort S; MuJoCo shake test in physics.batch; DexGraspNet's energy written in sandbox.run).

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
