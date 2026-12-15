---
name: ogbench-manip
title: OGBench manipulation (cube, scene, puzzle)
description: The manipulation half of the offline goal-conditioned benchmark (Berkeley, 2024; MIT; 530 stars): cube (single to octuple), scene (drawer, window, buttons that lock them) and puzzle (button grids) with a UR5e and Robotiq gripper, each with 
aliases: ogbench manip
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); Menagerie UR5e + Robotiq (BSD/Apache), hand-made props (assets); MIT, hosted datasets (data)
---
# OGBench manipulation (cube, scene, puzzle)

## What it measures

The manipulation half of the offline goal-conditioned benchmark (Berkeley, 2024; MIT; 530 stars): cube (single to octuple), scene (drawer, window, buttons that lock them) and puzzle (button grids) with a UR5e and Robotiq gripper, each with datasets of 1M to 100M steps and five fixed evaluation goals. MuJoCo.

- **Tasks:** 13
- **Success check:** goal-conditioned: all objects within threshold of goal state
- **Observations:** state or 64px RGB
- **Actions:** 5-D
- **Language instructions:** no
- **Demonstrations:** 1M-100M step play datasets, npz

## Environment

- **Engine:** MuJoCo
- **Scenes:** 1 table
- **Objects:** cubes, drawer, window, buttons
- **Robots:** UR5e + Robotiq 2F-85
- **Definition files:** ogbench/manipspace/envs + descriptions/*.xml + oracles/{markov,plan}
- **Assets come from:** hand-made

`ogbench/manipspace/envs/*.py` over MJCF in `ogbench/manipspace/descriptions/` (Menagerie UR5e and Robotiq plus props); scripted data collectors in `manipspace/oracles/{markov,plan}/`; success when every object is within a threshold of the goal state.

## Build it in Render Box

Verdict: **today**. today.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files* (MJCF props and an environment class). Props from `cad.build`; goal states are saved states from `physics.run`; data from oracles under `physics.control`, volume with `physics.batch`.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/ogbench-manip/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

The repository's scripted oracles on the five evaluation goals a task, 50 seeds: success equal within 2 of 50.

## Sources

- Code: https://github.com/seohongpark/ogbench
- Paper: arxiv.org/abs/2410.20092
- Licence of code: MIT
- Licence of assets: Menagerie UR5e + Robotiq (BSD/Apache), hand-made props
- Licence of data: MIT, hosted datasets
- Files read: `ogbench/manipspace/oracles/plan`; `ogbench/manipspace/descriptions/universal_robots_ur5e`

## Not available yet

A dataset writer for its npz layout; oracles for new props.

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
