---
name: internutopia
title: InternUtopia / GRUtopia (GRScenes, GRBench)
description: Humanoid and quadruped benchmarks in designer scenes on Isaac Sim.
aliases: internutopia
systems: bimanual-and-mobile-manipulator, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, mapping-localisation-and-navigation
licence: MIT (code); GRScenes: CC-BY-NC-SA-4.0 (assets); as assets (data)
---
# InternUtopia / GRUtopia (GRScenes, GRBench)

## What it measures

Humanoid and quadruped benchmarks in designer scenes on Isaac Sim.

- **Tasks:** 3 benchmarks (object loco-navigation, social loco-navigation, loco-manipulation)
- **Success check:** task metrics in internutopia_extension/configs/tasks/*.py and core/task/task.py (distance, object relation)
- **Observations:** RGB-D, proprioception, NPC dialogue
- **Actions:** joint-level via learned locomotion controllers
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** Isaac Sim
- **Scenes:** GRScenes-100 released (100k promised)
- **Objects:** ~2.9k interactive objects in the released set
- **Robots:** Unitree H1/G1, Aliengo, Franka, JetBot
- **Definition files:** USD scenes + Python config objects (scene, robots, tasks, metrics): internutopia/core/task/task.py, core/scene/scene.py
- **Assets come from:** hand-made (designer scenes)

- `internutopia/core/task/task.py`, `core/scene/scene.py`, `internutopia_extension/configs/tasks/*.py`.

Isaac Sim is licence-gated; GRScenes are CC-BY-NC-SA.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **equivalent tasks on MuJoCo with Menagerie's H1, G1 and Go2**.

See the plan of its host suite. Equivalent tasks on MuJoCo with Menagerie's H1, G1 and Go2.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/internutopia/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/Sage-PhysicalAI/InternUtopia
- Paper: https://arxiv.org/abs/2407.10943
- Licence of code: MIT
- Licence of assets: GRScenes: CC-BY-NC-SA-4.0
- Licence of data: as assets
- Files read: `internutopia/core/task/task.py`; `internutopia_extension/configs/tasks/manipulation_task.py`

## Not available yet

- Navmesh op for room-scale scenes: geodesic distance, reachable sampling, goal viewpoints, SPL (engine, M; Recast/Detour (zlib licence))
- Animated human avatars inside the simulated home as partners or obstacles (engine, M; human.build + motion.match figures replayed as MuJoCo mocap bodies)
- Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement (asset source, M; ProcTHOR generation code (Apache-2.0); Infinigen Indoors (BSD-3-Clause))

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
22. Navmesh operation (Recast, zlib licence) over a room-scale scene, with geodesic distance and shortest paths for SPL (operation, effort M)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
