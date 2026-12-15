---
name: rocobench
title: RoCoBench
description: Six multi-robot collaboration tasks in MuJoCo where language-model agents talk, agree on waypoints and hand them to a motion planner; plus a text-only reasoning set.
aliases: multi-arm LLM collaboration
systems: rigid-bodies-and-contact, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); MuJoCo Menagerie robots and in-repo objects (assets); MIT (data)
---
# RoCoBench

## What it measures

Six multi-robot collaboration tasks in MuJoCo where language-model agents talk, agree on waypoints and hand them to a motion planner; plus a text-only reasoning set. 267 stars, MIT.

- **Tasks:** 6
- **Success check:** per-task goal checks in the task classes
- **Observations:** text state
- **Actions:** waypoint plans from model dialogue, then motion planning
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** MuJoCo
- **Scenes:** 6
- **Robots:** UR5e, Franka Panda, Humanoid arms
- **Definition files:** rocobench/envs/*.py over MJCF scenes
- **Assets come from:** hand-made

Task classes over MJCF scenes with Menagerie robots; `prompting/dialog_prompter.py` and `plan_prompter.py` run the dialogue; `prompting/feedback.py` returns collision and reachability faults.

MuJoCo Menagerie and in-repo objects.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Native files*: MJCF scenes are what Render Box writes; its task classes would load ours once the class is written.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/rocobench/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Two new tasks in its class form; its own planner and prompts run unchanged.

## Sources

- Code: https://github.com/MandiZhao/robot-collab
- Paper: https://arxiv.org/abs/2307.04738
- Licence of code: MIT
- Licence of assets: MuJoCo Menagerie robots and in-repo objects
- Licence of data: MIT
- Files read: `prompting/dialog_prompter.py (tree)`; `arXiv abstract`

## Not available yet

- No environment object.
- No multi-arm motion planner as an operation.

What it needs, in one line: No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class; No multi-agent interface: several policies acting in one world each step

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
