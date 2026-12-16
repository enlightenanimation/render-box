---
name: navsim
title: NAVSIM
description: Non-reactive simulation over nuPlan and OpenScene logs (NeurIPS 2024; v2 2025): the planner outputs one 4-second trajectory from camera and lidar input and is scored by the PDM score (EPDMS in v2).
aliases: driving non-reactive sim
systems: road-vehicle-and-driving
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); nuPlan maps and sensors (CC BY-NC-SA 4.0, from memory) (assets); OpenScene / nuPlan logs (data)
---
# NAVSIM

## What it measures

Non-reactive simulation over nuPlan and OpenScene logs (NeurIPS 2024; v2 2025): the planner outputs one 4-second trajectory from camera and lidar input and is scored by the PDM score (EPDMS in v2). Hosted the CVPR challenges.

- **Tasks:** unclear
- **Success check:** PDM score: collisions, drivable area, progress, time-to-collision, comfort
- **Observations:** 8 cameras, lidar
- **Actions:** a 4-second trajectory
- **Language instructions:** no
- **Demonstrations:** nuPlan logs

## Environment

- **Engine:** none: log replay with a non-reactive 4-second rollout
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** ego car
- **Definition files:** scene filters over nuPlan logs; metric caches
- **Assets come from:** recorded

Scene filters in `navsim/planning/script/config/common/train_test_split/scene_filter/*.yaml` select frames; `navsim/evaluate/pdm_score.py` scores a trajectory against the logged scene. v2 adds synthetic views from 3D Gaussian reconstructions for a second stage.

Code Apache-2.0; data from OpenScene and nuPlan, non-commercial.

## Build it in Render Box

Verdict: **blocked**. blocked.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(native files). As nuPlan. Its v2 route (new views from splats) is close to what `splat.train` makes, but the scenes are still licensed logs.

## Checks

Score the constant-velocity and PDM-Closed baselines on any synthetic split and compare with their published scores.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/autonomousvision/navsim
- Paper: https://arxiv.org/abs/2406.15349
- Licence of code: Apache-2.0
- Licence of assets: nuPlan maps and sensors (CC BY-NC-SA 4.0, from memory)
- Licence of data: OpenScene / nuPlan logs
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Environments are recorded real driving logs under non-commercial licences (licence, effort L; ScenarioNet description format filled with generated scenarios).
- Splat scenes are not rendered inside the simulation loop as camera observations (engine, effort M; gsplat or Brush render per step composited with MuJoCo).

What it needs, in one line: Environments are recorded real driving logs under non-commercial licences; Splat scenes are not rendered inside the simulation loop as camera observations

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
