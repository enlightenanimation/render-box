---
name: ai2thor-rearrangement
title: AI2-THOR Rearrangement Challenge (RoomR)
description: Restore a room to a goal arrangement: object poses and openness.
aliases: ai2thor rearrangement
systems: bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, mapping-localisation-and-navigation
licence: Apache-2.0 (code); Apache-2.0 (assets); Apache-2.0 (data)
---
# AI2-THOR Rearrangement Challenge (RoomR)

## What it measures

Restore a room to a goal arrangement: object poses and openness.

- **Tasks:** 2
- **Success check:** per-object pose (IoU or 1 cm position) and openness match to the goal state: rearrange/environment.py, rearrange/tasks.py; %FixedStrict
- **Observations:** RGB-D
- **Actions:** discrete nav + pickup, open, drop-to-goal
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Unity (AI2-THOR; ProcTHOR houses from 2022)
- **Scenes:** 120 iTHOR rooms; 10k ProcTHOR houses in 2022+
- **Objects:** 72 object types
- **Robots:** abstract agent
- **Definition files:** pickled episode lists: starting poses, target poses, openness per object
- **Assets come from:** hand-made + procedural

- `rearrange/environment.py`, `rearrange/tasks.py`; pickled episode lists of start and target poses.

Purely kinematic goals: the easiest THOR-family task to reproduce.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **equivalent tasks**.

See the plan of its host suite. Equivalent tasks: two states of one MJCF house; verifier compares poses and joint positions.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/ai2thor-rearrangement/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/allenai/ai2thor-rearrangement
- Paper: https://arxiv.org/abs/2103.16544
- Licence of code: Apache-2.0
- Licence of assets: Apache-2.0
- Licence of data: Apache-2.0
- Files read: `rearrange/environment.py`; `rearrange/tasks.py`

## Not available yet

- Discrete skill layer over physics (navigate-to, pick, place, open, toggle) with preconditions, as THOR and PARTNR expose (engine, M; none ready-made; mink IK in sandbox.run plus kinematic attach)
- Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement (asset source, M; ProcTHOR generation code (Apache-2.0); Infinigen Indoors (BSD-3-Clause))

What it needs, in one line: room-scale scenes, navmesh and fast rendering; object-state logic

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
27. Household equivalent on MuJoCo, or ProcTHOR house JSON out using AI2-THOR's asset ids (exporter, effort L)
