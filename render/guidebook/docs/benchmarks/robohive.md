---
name: robohive
title: RoboHive
description: A unified MuJoCo suite gathering Adroit, Franka Kitchen, the multi-task kitchen (FrankaKitchen-v1 variants), TCDM hand-object tasks, MyoSuite muscles and quadrupeds, about 120 environments (Vikash Kumar, Meta and UW, 2023; Apache-2.0; 636 s
aliases: unified MuJoCo suites
systems: fixed-base-arm-and-gripper, dexterous-hand, quadruped-and-legged-robot, human-body-and-biomechanics
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); sim models via submodules (Apache-2.0 mostly; some object sets differ) (assets); RoboSet real data, CC BY (data)
---
# RoboHive

## What it measures

A unified MuJoCo suite gathering Adroit, Franka Kitchen, the multi-task kitchen (FrankaKitchen-v1 variants), TCDM hand-object tasks, MyoSuite muscles and quadrupeds, about 120 environments (Vikash Kumar, Meta and UW, 2023; Apache-2.0; 636 stars).

- **Tasks:** 120
- **Success check:** get_reward_dict 'solved' key per env
- **Observations:** state or visual dict keys
- **Actions:** joint or end-effector
- **Language instructions:** no
- **Demonstrations:** RoboSet teleop for kitchen tasks

## Environment

- **Engine:** MuJoCo
- **Scenes:** kitchen, tabletop, hand, myo suites
- **Objects:** varies
- **Robots:** Franka, Fetch, Adroit, Shadow, D'Manus, Myo hand/arm, quadrupeds
- **Definition files:** env class + gym register kwargs (model_path MJCF, obs_keys, weighted_reward_keys, target ranges) in robohive/envs/<suite>/__init__.py
- **Assets come from:** hand-made

gym.register calls in `robohive/envs/<suite>/__init__.py` pass everything as keyword arguments to a shared environment class: `model_path` (MJCF), `obs_keys`, `weighted_reward_keys`, target ranges, robot site names. `get_reward_dict` returns a `solved` flag. Models come from submodules.

## Build it in Render Box

Verdict: **today**. today.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*. Because an environment is an MJCF path plus a dict of keys, a model writes one registration block and the MJCF, and RoboHive loads it.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/robohive/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Replay stored trajectories for the kitchen and hand suites: solved flag equal.

## Sources

- Code: https://github.com/vikashplus/robohive
- Paper: arxiv.org/abs/2310.06828
- Licence of code: Apache-2.0
- Licence of assets: sim models via submodules (Apache-2.0 mostly; some object sets differ)
- Licence of data: RoboSet real data, CC BY
- Files read: `robohive/envs/arms/franka`; `robohive/envs/multi_task/common`

## Not available yet

- RoboHive in a harness image.

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
