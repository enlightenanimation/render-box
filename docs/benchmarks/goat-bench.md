---
name: goat-bench
title: GOAT-Bench
description: Lifelong navigation to 5-10 goals an episode given as category, language or image, in 181 HM3D scenes.
aliases: goat bench, multi-modal lifelong navigation
systems: bimanual-and-mobile-manipulator, wheeled-and-tracked-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: none stated (code); HM3D-Semantics (Matterport terms) (assets); with repo (data)
---
# GOAT-Bench

## What it measures

Lifelong navigation to 5-10 goals an episode given as category, language or image, in 181 HM3D scenes.

- **Tasks:** 1
- **Success check:** per-subtask success within 1 m of a goal viewpoint and SPL: goat_bench/measurements/nav.py, task/goat_task.py
- **Observations:** RGB-D, GPS+compass, goal as category, language or image
- **Actions:** discrete nav actions
- **Language instructions:** yes
- **Demonstrations:** 680k training episodes (shortest-path derived)

## Environment

- **Engine:** Habitat-Sim
- **Scenes:** 181 HM3D scenes
- **Objects:** 312 categories
- **Robots:** Stretch-like agent
- **Definition files:** episode json.gz with 5-10 sequential goals of three modalities (dataset/goat_dataset.py); Habitat Hydra configs
- **Assets come from:** scanned set

- `goat_bench/dataset/goat_dataset.py`, `task/goat_task.py`, `measurements/nav.py`.

HM3D is under Matterport terms.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **native after the Habitat exporter**.

See the plan of its host suite. Native after the Habitat exporter.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/goat-bench/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/Ram81/goat-bench
- Paper: https://arxiv.org/abs/2404.06609
- Licence of code: none stated
- Licence of assets: HM3D-Semantics (Matterport terms)
- Licence of data: with repo
- Files read: `goat_bench/task/goat_task.py`; `goat_bench/dataset/goat_dataset.py`

## Not available yet

- Habitat exporter: scene dataset config, GLB stage and objects, URDF furniture, navmesh, episodes.json.gz (format exporter, L; habitat-sim and habitat-lab (MIT))
- Navmesh op for room-scale scenes: geodesic distance, reachable sampling, goal viewpoints, SPL (engine, M; Recast/Detour (zlib licence))
- Semantic annotation of produced homes: category, room, receptacle surfaces, segmentation ids (asset source, S; MuJoCo segmentation render; object ids from the builder)
- Matterport-derived scans (MP3D, HM3D) and HSSD are non-commercial: replace with own homes (licence, M; real2sim + splat.train for filmed rooms; ReplicaCAD (CC-BY-4.0); generated houses)
- Fast rasteriser for thousands of egocentric frames a second in navigation training (scale, L; habitat-sim renderer (MIT); Madrona batch renderer)

What it needs, in one line: Habitat exporter: scene dataset config, GLB stage and objects, URDF furniture, navmesh, episodes.json.gz; Navmesh op for room-scale scenes: geodesic distance, reachable sampling, goal viewpoints, SPL

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
22. Navmesh operation (Recast, zlib licence) over a room-scale scene, with geodesic distance and shortest paths for SPL (operation, effort M)
25. Habitat exporter: scene dataset config, GLB stage and objects, navmesh, episodes.json.gz, Hydra YAML (exporter, effort L)
