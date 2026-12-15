---
name: peract-rlbench18
title: PerAct 18-task RLBench protocol
description: The fixed evaluation most 3-D manipulation papers use: 18 RLBench tasks with 249 variations, 100 demonstrations each, 25 test episodes a task, four RGB-D cameras (peract/peract, Apache-2.0, 496 stars).
aliases: peract rlbench18
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); RLBench licence for envs (code); RLBench (assets); generated, shared on drive (data)
---
# PerAct 18-task RLBench protocol

## What it measures

The fixed evaluation most 3-D manipulation papers use: 18 RLBench tasks with 249 variations, 100 demonstrations each, 25 test episodes a task, four RGB-D cameras (`peract/peract`, Apache-2.0, 496 stars). PerAct2 adds 13 two-arm tasks; GemBench adds 44 test tasks in four generalisation levels.

- **Tasks:** 18
- **Success check:** RLBench conditions
- **Observations:** 4 RGB-D -> voxels
- **Actions:** next keyframe end-effector pose
- **Language instructions:** yes
- **Demonstrations:** 100 per task

## Environment

- **Engine:** CoppeliaSim (RLBench)
- **Scenes:** RLBench table
- **Objects:** RLBench
- **Robots:** Franka Panda
- **Definition files:** 18 chosen RLBench tasks with 249 variations; helpers/custom_rlbench_env.py
- **Assets come from:** hand-made

RLBench's task pairs (see `rlbench.md`), wrapped by `helpers/custom_rlbench_env.py`, with keyframe extraction from demonstrations.

## Build it in Render Box

Verdict: **with small additions**. with small additions for equivalents; native blocked by CoppeliaSim and RLBench licences.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*: rebuild the 18 first; they are the highest-value slice of RLBench. Keyframes (gripper open or close, velocity near zero) come straight from a `physics.control` trace.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/peract-rlbench18/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

As rlbench.md, restricted to the 18 tasks.

## Sources

- Code: https://github.com/peract/peract
- Paper: arxiv.org/abs/2209.05451
- Licence of code: Apache-2.0 (code); RLBench licence for envs
- Licence of assets: RLBench
- Licence of data: generated, shared on drive
- Files read: `helpers/custom_rlbench_env.py`; `README.md`

## Not available yet

As `rlbench.md`.

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
31. Equivalent task packs for CoppeliaSim suites (RLBench's 100 tasks with variations and waypoints) on MuJoCo (exporter, effort L)
