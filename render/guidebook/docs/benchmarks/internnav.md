---
name: internnav
title: InternNav (VLN-PE and related navigation benchmarks)
description: Vision-and-language navigation with physical robots that can fall or get stuck.
aliases: internnav
systems: bimanual-and-mobile-manipulator, humanoid, wheeled-and-tracked-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: MIT (code); MP3D terms; GRScenes CC-BY-NC-SA (assets); mixed (data)
---
# InternNav (VLN-PE and related navigation benchmarks)

## What it measures

Vision-and-language navigation with physical robots that can fall or get stuck.

- **Tasks:** VLN-PE R2R/GRU splits, VLN-CE R2R/RxR, visual nav
- **Success check:** SR, SPL, nDTW plus fall and stuck rates: internnav/configs/trainer/eval.py and evaluator classes
- **Observations:** egocentric RGB-D
- **Actions:** velocity commands through a locomotion policy, or discrete steps
- **Language instructions:** yes
- **Demonstrations:** InternData-N1 trajectories in LeRobot format

## Environment

- **Engine:** Isaac Sim (physical VLN) + Habitat (VLN-CE)
- **Scenes:** MP3D 90 + GRScenes
- **Objects:** n/a
- **Robots:** Unitree H1/G1, Aliengo, Turtlebot/Carter
- **Definition files:** episode JSON in VLN-CE form + USD scenes; LeRobot-format training sets
- **Assets come from:** scanned + hand-made

- `internnav/configs/trainer/eval.py`, `task.py`; VLN-CE episodes plus USD scenes.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **equivalent**.

See the plan of its host suite. Equivalent: VLN-CE episodes on a MuJoCo home with a walking policy.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/Sage-PhysicalAI/InternNav
- Paper: https://arxiv.org/abs/2507.13019
- Licence of code: MIT
- Licence of assets: MP3D terms; GRScenes CC-BY-NC-SA
- Licence of data: mixed
- Files read: `internnav/configs/trainer/eval.py`; `internnav/configs/trainer/task.py`

## Not available yet

- Navmesh op for room-scale scenes: geodesic distance, reachable sampling, goal viewpoints, SPL (engine, M; Recast/Detour (zlib licence))
- Matterport-derived scans (MP3D, HM3D) and HSSD are non-commercial: replace with own homes (licence, M; real2sim + splat.train for filmed rooms; ReplicaCAD (CC-BY-4.0); generated houses)
- Fast rasteriser for thousands of egocentric frames a second in navigation training (scale, L; habitat-sim renderer (MIT); Madrona batch renderer)

What it needs, in one line: room-scale scenes, navmesh and fast rendering; object-state logic

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
22. Navmesh operation (Recast, zlib licence) over a room-scale scene, with geodesic distance and shortest paths for SPL (operation, effort M)
