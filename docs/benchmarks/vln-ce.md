---
name: vln-ce
title: VLN-CE (R2R-CE, RxR-CE)
description: R2R and RxR moved into continuous Habitat scenes with low-level steps; the evaluation used by current navigation foundation models.
aliases: vln ce
systems: bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: MIT (code); Matterport3D terms of use (assets); with repo (data)
---
# VLN-CE (R2R-CE, RxR-CE)

## What it measures

R2R and RxR moved into continuous Habitat scenes with low-level steps; the evaluation used by current navigation foundation models.

- **Tasks:** 2
- **Success check:** stop within 3 m; SR, SPL, nDTW, SDTW in habitat_extensions/measures.py
- **Observations:** egocentric RGB-D
- **Actions:** forward 0.25 m, turn 15 degrees, stop
- **Language instructions:** yes
- **Demonstrations:** 4,475 R2R-CE trajectories; RxR-CE 126k instructions

## Environment

- **Engine:** Habitat-Sim
- **Scenes:** 90 MP3D scenes
- **Objects:** n/a
- **Robots:** cylinder agent
- **Definition files:** episode json.gz (start pose, reference path, instruction tokens) + MP3D .glb and .navmesh; habitat_extensions/task.py
- **Assets come from:** scanned set

- Scenes: MP3D `.glb` with `.navmesh`.
- Episodes: `.json.gz` with start pose, reference path and instruction tokens; task in `habitat_extensions/task.py`.
- Measures: `habitat_extensions/measures.py` (path length, oracle success, SR, SPL, nDTW, SDTW); stop within 3 m.

Code MIT; scenes under Matterport terms.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **native files after the Habitat exporter**.

As the Habitat plan: a home exported as GLB with a navmesh, reference paths from geodesic shortest paths, instructions written by a model. Equivalent on MuJoCo: a cylinder agent on the same floor plan with the measures recomputed from a 2D occupancy grid.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/vln-ce/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Shortest-path follower on 200 episodes must reach success 1.0; nDTW of the reference path against itself must be 1.0.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (4,475 R2R-CE trajectories; RxR-CE 126k instructions), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite.** VLN-CE (R2R-CE, RxR-CE) cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/jacobkrantz/VLN-CE
- Paper: https://arxiv.org/abs/2004.02857
- Licence of code: MIT
- Licence of assets: Matterport3D terms of use
- Licence of data: with repo
- Files read: `habitat_extensions/measures.py`; `habitat_extensions/task.py`

## Not available yet

- Habitat exporter: scene dataset config, GLB stage and objects, URDF furniture, navmesh, episodes.json.gz (format exporter, L; habitat-sim and habitat-lab (MIT))
- Navmesh op for room-scale scenes: geodesic distance, reachable sampling, goal viewpoints, SPL (engine, M; Recast/Detour (zlib licence))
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
