---
name: vmas
title: VMAS
description: About forty 2D multi-robot scenarios (2022, Cambridge) on a vectorised PyTorch physics: transport, flocking, navigation, football, balance, wheel, passage.
aliases: multi-robot
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: GPL-3.0 (code); procedural shapes (assets); none (data)
---
# VMAS

## What it measures

About forty 2D multi-robot scenarios (2022, Cambridge) on a vectorised PyTorch physics: transport, flocking, navigation, football, balance, wheel, passage. The main benchmark for multi-robot RL with BenchMARL.

- **Tasks:** 40
- **Success check:** scenario reward()/done()
- **Observations:** vector, lidar
- **Actions:** force 2D
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** own vectorised 2D physics (PyTorch)
- **Robots:** holonomic/diff-drive agents
- **Definition files:** vmas/scenarios/*.py BaseScenario (make_world, reset_world_at, reward, observation)
- **Assets come from:** procedural

One file a scenario in `vmas/scenarios/` subclassing `BaseScenario` in `vmas/simulator/scenario.py`: `make_world` (agents, landmarks, joints), `reset_world_at`, `observation`, `reward`, `done`.

No assets. Code GPL-3.0.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Each scenario is planar bodies with forces, which is an MJCF with slide joints; `physics.batch` vectorises it. The per-agent interface and per-step policies are what is missing.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/vmas/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Heuristic policies shipped with each scenario, 100 seeds; mean return within 5 percent after matching mass and drag.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/proroklab/VectorizedMultiAgentSimulator
- Paper: arxiv:2207.03530
- Licence of code: GPL-3.0
- Licence of assets: procedural shapes
- Licence of data: none
- Files read: `README`; `LICENSE`

## Not available yet

- No multi-agent interface: several policies acting in one world each step (exporter, effort S; PettingZoo parallel API).
- Closed-loop rollouts at scale: physics.batch holds ctrl constant for the whole run (scale, effort M; mujoco.rollout threads, MuJoCo Warp).
- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).

What it needs, in one line: No multi-agent interface: several policies acting in one world each step; Closed-loop rollouts at scale: physics.batch holds ctrl constant for the whole run

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
