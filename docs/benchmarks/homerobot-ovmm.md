---
name: homerobot-ovmm
title: HomeRobot OVMM (Open-Vocabulary Mobile Manipulation challenge)
description: Move an object of a named category from one receptacle to another in 60 HSSD homes with a Stretch; simulation and real-world challenge.
aliases: homerobot ovmm, open-vocabulary mobile manipulation sim+real
systems: bimanual-and-mobile-manipulator, wheeled-and-tracked-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, mapping-localisation-and-navigation
licence: MIT (code); HSSD CC-BY-NC-4.0; objects from AI2-THOR, ABO (CC-BY-NC), Google Scanned Objects (CC-BY), HSSD (assets); as assets (data)
---
# HomeRobot OVMM (Open-Vocabulary Mobile Manipulation challenge)

## What it measures

Move an object of a named category from one receptacle to another in 60 HSSD homes with a Stretch; simulation and real-world challenge.

- **Tasks:** 1
- **Success check:** staged measures: found object, picked, found receptacle, placed on goal receptacle (stable, on the right surface) in Habitat ovmm measures; partial success score
- **Observations:** RGB-D, pose, joint state, optional ground-truth semantics
- **Actions:** base waypoints or velocity, arm joints, gripper; skill API
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** Habitat-Sim + real Hello Robot Stretch
- **Scenes:** 60 HSSD homes (38 train, 12 val, 10 test)
- **Objects:** 2,535 object models in 129 categories
- **Robots:** Stretch RE2
- **Definition files:** Habitat OVMM episodes json.gz with receptacle viewpoints; env in src/home_robot_sim/home_robot_sim/env/habitat_ovmm_env/habitat_ovmm_env.py; projects/habitat_ovmm/evaluator.py
- **Assets come from:** hand-made (HSSD) + mixed object sets

- `src/home_robot_sim/home_robot_sim/env/habitat_ovmm_env/habitat_ovmm_env.py`, `projects/habitat_ovmm/evaluator.py`; Habitat OVMM episodes with receptacle viewpoints; staged partial success.

HSSD is non-commercial; ABO objects too.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **equivalent task on MuJoCo with Menagerie's Stretch**.

See the plan of its host suite. Equivalent task on MuJoCo with Menagerie's Stretch; native after the Habitat exporter.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/homerobot-ovmm/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/facebookresearch/home-robot
- Paper: https://arxiv.org/abs/2306.11565
- Licence of code: MIT
- Licence of assets: HSSD CC-BY-NC-4.0; objects from AI2-THOR, ABO (CC-BY-NC), Google Scanned Objects (CC-BY), HSSD
- Licence of data: as assets
- Files read: `projects/habitat_ovmm/evaluator.py`; `src/home_robot_sim/home_robot_sim/env/habitat_ovmm_env/habitat_ovmm_env.py`

## Not available yet

- Habitat exporter: scene dataset config, GLB stage and objects, URDF furniture, navmesh, episodes.json.gz (format exporter, L; habitat-sim and habitat-lab (MIT))
- Navmesh op for room-scale scenes: geodesic distance, reachable sampling, goal viewpoints, SPL (engine, M; Recast/Detour (zlib licence))
- Checked mobile manipulators as MJCF with base, arm and grasp controllers: Stretch, Fetch, Spot arm, Tiago, R1 (asset source, S; MuJoCo Menagerie (per-model open licences))
- Semantic annotation of produced homes: category, room, receptacle surfaces, segmentation ids (asset source, S; MuJoCo segmentation render; object ids from the builder)
- Matterport-derived scans (MP3D, HM3D) and HSSD are non-commercial: replace with own homes (licence, M; real2sim + splat.train for filmed rooms; ReplicaCAD (CC-BY-4.0); generated houses)

What it needs, in one line: room-scale scenes, navmesh and fast rendering; object-state logic

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
22. Navmesh operation (Recast, zlib licence) over a room-scale scene, with geodesic distance and shortest paths for SPL (operation, effort M)
25. Habitat exporter: scene dataset config, GLB stage and objects, navmesh, episodes.json.gz, Hydra YAML (exporter, effort L)
