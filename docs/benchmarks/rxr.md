---
name: rxr
title: RxR (Room-Across-Room)
description: 126k multilingual instructions with pose traces over the R2R buildings.
aliases: rxr
systems: bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: CC-BY-4.0 (repo) (code); Matterport3D terms of use (assets); CC-BY-4.0 (data)
---
# RxR (Room-Across-Room)

## What it measures

126k multilingual instructions with pose traces over the R2R buildings.

- **Tasks:** 1
- **Success check:** nDTW and SDTW against the reference path
- **Observations:** panoramas or RGB-D
- **Actions:** graph hop or low-level steps
- **Language instructions:** yes
- **Demonstrations:** 126k instructions in English, Hindi, Telugu; 16.5k paths

## Environment

- **Engine:** Matterport3D Simulator / Habitat (RxR-CE)
- **Scenes:** 90 MP3D scenes
- **Objects:** n/a
- **Robots:** none
- **Definition files:** jsonl guide and follower annotations with time-aligned pose traces
- **Assets come from:** scanned set

- jsonl guide and follower annotations; nDTW and SDTW.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **as R2R**.

See the plan of its host suite. As R2R; pose-trace timing has no synthetic equivalent.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/rxr/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/google-research-datasets/RxR
- Paper: https://arxiv.org/abs/2010.07954
- Licence of code: CC-BY-4.0 (repo)
- Licence of assets: Matterport3D terms of use
- Licence of data: CC-BY-4.0
- Files read: `README.md`; `marky-mT5/README.md`

## Not available yet

- Panorama graph exporter: viewpoints, connectivity JSON and skybox renders of a home (format exporter, S; Blender equirectangular camera; Matterport3DSimulator (MIT))
- Matterport-derived scans (MP3D, HM3D) and HSSD are non-commercial: replace with own homes (licence, M; real2sim + splat.train for filmed rooms; ReplicaCAD (CC-BY-4.0); generated houses)

What it needs, in one line: room-scale scenes, navmesh and fast rendering; object-state logic

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
25. Habitat exporter: scene dataset config, GLB stage and objects, navmesh, episodes.json.gz, Hydra YAML (exporter, effort L)
