---
name: gymnasium-robotics-fetch-hand
title: Gymnasium-Robotics Fetch and Shadow Hand
description: The goal-conditioned tasks from OpenAI's 2018 robotics release, kept by Farama (MIT): FetchReach, Push, Slide, PickAndPlace, and HandReach plus block, egg and pen reorientation, with touch-sensor variants.
aliases: goal-conditioned, gymnasium robotics fetch hand
systems: fixed-base-arm-and-gripper, dexterous-hand
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); in repo (assets); none (data)
---
# Gymnasium-Robotics Fetch and Shadow Hand

## What it measures

The goal-conditioned tasks from OpenAI's 2018 robotics release, kept by Farama (MIT): FetchReach, Push, Slide, PickAndPlace, and HandReach plus block, egg and pen reorientation, with touch-sensor variants. MuJoCo.

- **Tasks:** 12
- **Success check:** goal distance under threshold (compute_reward / _is_success)
- **Observations:** goal-conditioned state dict
- **Actions:** 4-D or 20-D
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** MuJoCo
- **Scenes:** 1 each
- **Objects:** cube, block, egg, pen
- **Robots:** Fetch, Shadow Dexterous Hand
- **Definition files:** envs/fetch/*.py, envs/shadow_dexterous_hand/*.py + assets/fetch, assets/hand XML
- **Assets come from:** hand-made

Classes under `gymnasium_robotics/envs/fetch/` and `envs/shadow_dexterous_hand/`, each loading one MJCF from `envs/assets/{fetch,hand}/`; a goal sampler; success when the achieved goal is within a distance (0.05 m) or rotation threshold of the desired goal.

## Build it in Render Box

Verdict: **today**. today.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*: one MJCF and a goal range. New objects from `cad.build`; `physics.batch` for training volume; the distance threshold is the verifier.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/gymnasium-robotics-fetch-hand/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

A trained HER policy from the baselines zoo on 100 goals a task: success within 3 points.

## Sources

- Code: https://github.com/Farama-Foundation/Gymnasium-Robotics
- Paper: arxiv.org/abs/1802.09464
- Licence of code: MIT
- Licence of assets: in repo
- Licence of data: none
- Files read: `gymnasium_robotics/envs/assets/fetch`; `gymnasium_robotics/envs/assets/hand`

## Not available yet

Nothing of weight.

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
