---
name: habitat-objectnav
title: Habitat Challenge ObjectNav / HM3D-OVON
description: The Habitat Challenge navigation tracks (2020 to 2023) and their open-vocabulary successor: find an instance of a named object category in an unseen scanned home.
aliases: habitat objectnav, object-goal navigation
systems: bimanual-and-mobile-manipulator, wheeled-and-tracked-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: MIT (code); HM3D (non-commercial) (assets); see repo (data)
---
# Habitat Challenge ObjectNav / HM3D-OVON

## What it measures

The Habitat Challenge navigation tracks (2020 to 2023) and their open-vocabulary successor: find an instance of a named object category in an unseen scanned home. Success is stopping within 1 m with the object in view; SPL weighs path length. One of the most reported embodied results.

- **Success check:** see owning thread's line
- **Observations:** RGB and/or state
- **Actions:** joint or ee
- **Language instructions:** no
- **Demonstrations:** see repo

## Environment

- **Engine:** Habitat
- **Robots:** LoCoBot/Stretch
- **Definition files:** see owning thread's line
- **Assets come from:** scanned set

Episode files (`*.json.gz`: scene id, start pose, goal category and viewpoints) over HM3D scene meshes with semantic annotations, a Habitat config YAML (sensors, action space, step size) and measures (`Success`, `SPL`, `SoftSPL`) in habitat-lab. See the `habitat` and `hm3d-ovon` anatomies for file paths.

HM3D: 1,000 scanned buildings, free for non-commercial research. Code MIT.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(native files). A house can be made (Blender, or a filmed room through `real2sim.reconstruct`) and exported as a mesh with object labels, and episode JSON is easy to write in `sandbox.run`. Missing are the navmesh, the geodesic distances each episode stores, and a runner.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/habitat-objectnav/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Load generated scenes in habitat-sim and run its shortest-path follower to every goal; all episodes must be reachable with SPL 1.

Read through `gh api` on 13 Dec 2026; nothing was run.

### Prove it, step by step

1. What can be proved today is the geometry and the files: `physics.run` with `measures` penetration, energy, limits and speed on every scene you made, and the package's own verifier scoring the empty submission 0 and its oracle 1 (`render ale lint` after `render ale export`).
2. Equivalence with the original cannot be claimed: its engine is not carried and no equivalent task runs the same dynamics. Say so in the task's notes.

## Sources

- Code: https://github.com/facebookresearch/habitat-challenge
- Paper: arxiv:2006.13171
- Licence of code: MIT
- Licence of assets: HM3D (non-commercial)
- Licence of data: see repo
- Files read: `README`; `LICENSE`

## Not available yet

- No room-scale scene engine: navmesh, shortest-path oracle and thousands of rendered frames a second (engine, effort L; habitat-sim (MIT), recast navigation, Madrona).
- Scenes are scanned buildings under non-commercial terms (licence, effort M; real2sim.* and splat.train on filmed rooms; ProcTHOR or Infinigen Indoors generated houses).
- No Habitat episode and scene-dataset writer (json.gz episodes, scene_dataset_config, semantic labels) (format exporter, effort M; habitat-sim's own tools).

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
