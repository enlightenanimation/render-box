---
name: d4rl-manip
title: D4RL manipulation sets (kitchen, adroit)
description: Fixed offline datasets over Franka Kitchen and Adroit (Berkeley and Google, 2020; now Farama's Minari): kitchen complete, partial and mixed; Adroit human, cloned and expert.
aliases: d4rl manip
systems: fixed-base-arm-and-gripper, dexterous-hand, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); underlying envs (assets); CC BY 4.0 / Apache (data)
---
# D4RL manipulation sets (kitchen, adroit)

## What it measures

Fixed offline datasets over Franka Kitchen and Adroit (Berkeley and Google, 2020; now Farama's Minari): kitchen complete, partial and mixed; Adroit human, cloned and expert. The benchmark is the data plus a normalised score between a random and an expert policy.

- **Tasks:** 11
- **Success check:** env success
- **Observations:** state
- **Actions:** joint
- **Language instructions:** no
- **Demonstrations:** fixed offline datasets, HDF5

## Environment

- **Engine:** MuJoCo
- **Scenes:** kitchen, adroit
- **Objects:** as source envs
- **Robots:** Franka, Adroit
- **Definition files:** dataset registry over Franka Kitchen and Adroit envs
- **Assets come from:** hand-made

The source environments (see `franka-kitchen.md`, `adroit.md`) and HDF5 files of observations, actions, rewards and terminals.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files* at the dataset level: a writer from `rows.npz` traces to Minari's HDF5. Random and expert reference returns come from two `physics.batch` runs.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/d4rl-manip/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Normalised score of the dataset's behaviour policy recomputed from our writer's files equals the stored one within 1 point.

## Sources

- Code: https://github.com/Farama-Foundation/D4RL
- Paper: arxiv.org/abs/2004.07219
- Licence of code: Apache-2.0
- Licence of assets: underlying envs
- Licence of data: CC BY 4.0 / Apache
- Files read: `d4rl/gym_bullet/gym_envs.py`; `README.md`

## Not available yet

The dataset writer; an expert policy for new tasks.

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
