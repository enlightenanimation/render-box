---
name: reverie
title: REVERIE
description: Navigate to and point at a remote object: 21,702 instructions, 4,140 objects.
aliases: 
systems: bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: none stated (code); Matterport3D terms of use (assets); with repo (data)
---
# REVERIE

## What it measures

Navigate to and point at a remote object: 21,702 instructions, 4,140 objects.

- **Tasks:** 1
- **Success check:** remote grounding success: stop where the target is visible and choose its box: tasks/REVERIE/eval_release.py
- **Observations:** panoramas + object boxes
- **Actions:** graph hop + pick a box
- **Language instructions:** yes
- **Demonstrations:** 21,702 instructions

## Environment

- **Engine:** Matterport3D Simulator
- **Scenes:** 90 MP3D scenes
- **Objects:** 4,140 target objects
- **Robots:** none
- **Definition files:** R2R-style JSON with object ids + per-viewpoint bounding box files
- **Assets come from:** scanned set

- `tasks/REVERIE/eval_release.py`; per-viewpoint object boxes.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **as R2R plus object boxes projected from the builder's object ids**.

See the plan of its host suite. As R2R plus object boxes projected from the builder's object ids.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/reverie/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/YuankaiQi/REVERIE
- Paper: https://arxiv.org/abs/1904.10151
- Licence of code: none stated
- Licence of assets: Matterport3D terms of use
- Licence of data: with repo
- Files read: `tasks/REVERIE/eval_release.py`; `tasks/REVERIE/env.py`

## Not available yet

- Panorama graph exporter: viewpoints, connectivity JSON and skybox renders of a home (format exporter, S; Blender equirectangular camera; Matterport3DSimulator (MIT))
- Semantic annotation of produced homes: category, room, receptacle surfaces, segmentation ids (asset source, S; MuJoCo segmentation render; object ids from the builder)
- Matterport-derived scans (MP3D, HM3D) and HSSD are non-commercial: replace with own homes (licence, M; real2sim + splat.train for filmed rooms; ReplicaCAD (CC-BY-4.0); generated houses)

What it needs, in one line: Panorama graph exporter: viewpoints, connectivity JSON and skybox renders of a home; Semantic annotation of produced homes: category, room, receptacle surfaces, segmentation ids

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
