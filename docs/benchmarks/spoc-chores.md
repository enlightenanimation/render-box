---
name: spoc-chores
title: SPOC / CHORES
description: Stretch navigation and fetch tasks in about 200k ProcTHOR-Objaverse houses, trained on planner demonstrations.
aliases: mobile manipulation in procedural houses, spoc chores
systems: bimanual-and-mobile-manipulator, wheeled-and-tracked-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: custom (NOASSERTION) (code); Objaverse per-object licences (assets); with repo (data)
---
# SPOC / CHORES

## What it measures

Stretch navigation and fetch tasks in about 200k ProcTHOR-Objaverse houses, trained on planner demonstrations.

- **Tasks:** CHORES: 4 base task types (ObjNav, Pickup, Fetch, RoomVisit), CHORES-L: 12
- **Success check:** task classes in tasks/*.py (fetch_task.py etc.) read THOR metadata; online_evaluation/online_evaluator.py
- **Observations:** two RGB cameras
- **Actions:** 20 discrete base and arm actions
- **Language instructions:** yes
- **Demonstrations:** ~100k shortest-path planner episodes

## Environment

- **Engine:** Unity (AI2-THOR, ProcTHOR-Objaverse houses)
- **Scenes:** ~200k procedural houses
- **Objects:** ~40k Objaverse assets
- **Robots:** Stretch RE1
- **Definition files:** house JSON (ProcTHOR format) + task spec dicts sampled by tasks/abstract_task_sampler.py
- **Assets come from:** procedural + Objaverse

- `tasks/fetch_task.py`, `tasks/abstract_task_sampler.py`, `online_evaluation/online_evaluator.py`.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **native through MolmoSpaces (same houses in MJCF)**.

See the plan of its host suite. Native through MolmoSpaces (same houses in MJCF).

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/spoc-chores/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/allenai/spoc-robot-training
- Paper: https://arxiv.org/abs/2312.02976
- Licence of code: custom (NOASSERTION)
- Licence of assets: Objaverse per-object licences
- Licence of data: with repo
- Files read: `tasks/fetch_task.py`; `online_evaluation/online_evaluator.py`

## Not available yet

- MolmoSpaces exporter: house MJCF with assets folder and benchmark episode JSON its evaluator loads (format exporter, S; molmospaces (Apache-2.0))
- Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement (asset source, M; ProcTHOR generation code (Apache-2.0); Infinigen Indoors (BSD-3-Clause))
- Navmesh op for room-scale scenes: geodesic distance, reachable sampling, goal viewpoints, SPL (engine, M; Recast/Detour (zlib licence))
- Checked mobile manipulators as MJCF with base, arm and grasp controllers: Stretch, Fetch, Spot arm, Tiago, R1 (asset source, S; MuJoCo Menagerie (per-model open licences))

What it needs, in one line: MolmoSpaces exporter: house MJCF with assets folder and benchmark episode JSON its evaluator loads; Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
22. Navmesh operation (Recast, zlib licence) over a room-scale scene, with geodesic distance and shortest paths for SPL (operation, effort M)
27. Household equivalent on MuJoCo, or ProcTHOR house JSON out using AI2-THOR's asset ids (exporter, effort L)
