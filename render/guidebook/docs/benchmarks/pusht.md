---
name: pusht
title: Push-T
description: Push a T-shaped block onto a target outline with a circular pusher; the single most repeated imitation-learning test (Diffusion Policy, 2023; huggingface/gym-pusht, Apache-2.0).
aliases: 2D planar pushing, pusht
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); none (drawn shapes) (assets); HF lerobot/pusht, MIT (data)
---
# Push-T

## What it measures

Push a T-shaped block onto a target outline with a circular pusher; the single most repeated imitation-learning test (Diffusion Policy, 2023; `huggingface/gym-pusht`, Apache-2.0). 2-D, on the pymunk physics library; 206 human demonstrations.

- **Tasks:** 1
- **Success check:** coverage of goal T area > 95%
- **Observations:** 96px RGB or keypoints
- **Actions:** 2-D target position
- **Language instructions:** no
- **Demonstrations:** 206 human demos

## Environment

- **Engine:** pymunk 2-D
- **Scenes:** 1
- **Objects:** 1 T block
- **Robots:** 2-D circle pusher
- **Definition files:** gym_pusht/envs/pusht.py
- **Assets come from:** procedural

One file, `gym_pusht/envs/pusht.py`: shapes drawn in code, random start pose, success when the block covers 95% of the target area.

## Build it in Render Box

Verdict: **today**. today.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent task*: a planar MuJoCo scene (T from `cad.build`, slide joints for the pusher), coverage computed from the final pose as polygon overlap in `sandbox.run`. Other shapes are free.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/pusht/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

The public Diffusion Policy checkpoint on 50 seeds: mean coverage within 0.05; engines differ, so this is equal difficulty only.

## Sources

- Code: https://github.com/huggingface/gym-pusht
- Paper: arxiv.org/abs/2303.04137
- Licence of code: Apache-2.0
- Licence of assets: none (drawn shapes)
- Licence of data: HF lerobot/pusht, MIT
- Files read: `gym_pusht/envs/pusht.py`; `gym_pusht/envs/pymunk_override.py`

## Not available yet

Nothing; pymunk itself is not run, so numbers are not comparable with the original.

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
