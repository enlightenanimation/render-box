---
name: voxposer
title: VoxPoser
description: A language model writes code that composes 3D value maps from a vision-language model; a planner follows them.
aliases: 
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); RLBench assets (assets); MIT (data)
---
# VoxPoser

## What it measures

A language model writes code that composes 3D value maps from a vision-language model; a planner follows them. Evaluated on RLBench tasks (CoppeliaSim, licence-gated). 842 stars, MIT.

- **Tasks:** 13
- **Success check:** RLBench task success
- **Observations:** RGB-D and object masks
- **Actions:** end-effector waypoints from model-composed value maps
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** CoppeliaSim (RLBench)
- **Robots:** Franka Panda
- **Definition files:** src/envs/rlbench_env.py and prompt files in src/prompts/rlbench/
- **Assets come from:** hand-made

`src/envs/rlbench_env.py` wraps RLBench; prompts in `src/prompts/rlbench/` (composer, affordance map and others); `src/LMP.py` runs the model programs.

RLBench.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks*: RLBench tasks rebuilt on MuJoCo (the plan), with the same observation wrapper: object masks and point clouds from `physics.control` frames.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/voxposer/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Its 13 tasks (count recalled) rebuilt; VoxPoser's own code runs against our wrapper.

## Sources

- Code: https://github.com/huangwl18/VoxPoser
- Paper: https://arxiv.org/abs/2307.05973
- Licence of code: MIT
- Licence of assets: RLBench assets
- Licence of data: MIT
- Files read: `src/envs/rlbench_env.py (tree)`; `src/prompts/rlbench/composer_prompt.txt (tree)`; `arXiv abstract`

## Not available yet

- RLBench equivalents on MuJoCo.
- No voxel or point-cloud observation helper.

What it needs, in one line: Manipulation primitive layer as operations: pick, place, grasp proposal, inverse kinematics, collision-free planning

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
31. Equivalent task packs for CoppeliaSim suites (RLBench's 100 tasks with variations and waypoints) on MuJoCo (exporter, effort L)
