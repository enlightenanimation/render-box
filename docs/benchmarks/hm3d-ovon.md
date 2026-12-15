---
name: hm3d-ovon
title: Habitat ObjectNav / HM3D-OVON
description: Open-vocabulary object-goal navigation, 379 categories in 181 HM3D scenes.
aliases: hm3d ovon
systems: bimanual-and-mobile-manipulator, wheeled-and-tracked-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: none stated (code); HM3D-Semantics (Matterport terms) (assets); with repo (data)
---
# Habitat ObjectNav / HM3D-OVON

## What it measures

Open-vocabulary object-goal navigation, 379 categories in 181 HM3D scenes.

- **Tasks:** 1
- **Success check:** stop within 1 m of a viewpoint of any goal instance; SR and SPL (Habitat nav measures)
- **Observations:** RGB(-D), GPS+compass, category text
- **Actions:** discrete nav actions
- **Language instructions:** yes
- **Demonstrations:** shortest-path and frontier demos for imitation

## Environment

- **Engine:** Habitat-Sim
- **Scenes:** 181 HM3D scenes (145 train, 36 val)
- **Objects:** 379 categories
- **Robots:** Stretch-like agent
- **Definition files:** episode json.gz per scene (ovon/dataset/ovon_dataset.py) with goals_by_category and view points
- **Assets come from:** scanned set

- `ovon/dataset/ovon_dataset.py` episodes with goal view points; Habitat nav measures.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **native after the Habitat exporter**.

See the plan of its host suite. Native after the Habitat exporter.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/hm3d-ovon/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/naokiyokoyama/ovon
- Paper: https://arxiv.org/abs/2310.06773
- Licence of code: none stated
- Licence of assets: HM3D-Semantics (Matterport terms)
- Licence of data: with repo
- Files read: `ovon/dataset/ovon_dataset.py`; `ovon/dataset/objectnav_dataset.py`

## Not available yet

- Habitat exporter: scene dataset config, GLB stage and objects, URDF furniture, navmesh, episodes.json.gz (format exporter, L; habitat-sim and habitat-lab (MIT))
- Navmesh op for room-scale scenes: geodesic distance, reachable sampling, goal viewpoints, SPL (engine, M; Recast/Detour (zlib licence))
- Semantic annotation of produced homes: category, room, receptacle surfaces, segmentation ids (asset source, S; MuJoCo segmentation render; object ids from the builder)
- Matterport-derived scans (MP3D, HM3D) and HSSD are non-commercial: replace with own homes (licence, M; real2sim + splat.train for filmed rooms; ReplicaCAD (CC-BY-4.0); generated houses)

What it needs, in one line: room-scale scenes, navmesh and fast rendering; object-state logic

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
22. Navmesh operation (Recast, zlib licence) over a room-scale scene, with geodesic distance and shortest paths for SPL (operation, effort M)
25. Habitat exporter: scene dataset config, GLB stage and objects, navmesh, episodes.json.gz, Hydra YAML (exporter, effort L)
