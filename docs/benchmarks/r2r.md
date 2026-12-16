---
name: r2r
title: Room-to-Room (R2R) and Matterport3D Simulator
description: The founding vision-and-language navigation task: 7,189 paths with 21,567 instructions through 90 scanned buildings, an agent hopping between panorama viewpoints.
aliases: r2r, vision-language navigation
systems: bimanual-and-mobile-manipulator, wheeled-and-tracked-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: MIT (code); Matterport3D terms of use (non-commercial research) (assets); with repo (data)
---
# Room-to-Room (R2R) and Matterport3D Simulator

## What it measures

The founding vision-and-language navigation task: 7,189 paths with 21,567 instructions through 90 scanned buildings, an agent hopping between panorama viewpoints.

- **Tasks:** 1
- **Success check:** stops within 3 m of the goal node; SR, SPL, nDTW computed in tasks/R2R/eval.py
- **Observations:** panoramic RGB at graph nodes
- **Actions:** pick a neighbouring viewpoint
- **Language instructions:** yes
- **Demonstrations:** 7,189 paths, 21,567 instructions

## Environment

- **Engine:** Matterport3D Simulator (panorama graph, no physics)
- **Scenes:** 90 buildings
- **Objects:** n/a
- **Robots:** none (viewpoint hopping)
- **Definition files:** connectivity/<scan>_connectivity.json graphs + skybox images + R2R_<split>.json (path, 3 instructions)
- **Assets come from:** scanned set

- World: `connectivity/<scan>_connectivity.json` (viewpoints, poses, visibility) and skybox images, served by `src/lib/MatterSim.cpp` and `NavGraph.cpp`.
- Episodes: `R2R_<split>.json` (scan, path of viewpoint ids, heading, three instructions).
- Success: stop within 3 m of the goal; SR, SPL, nDTW.

Simulator MIT; the scans are under Matterport's non-commercial terms.

## Build it in Render Box

Verdict: **with small additions**. with small additions (original scans blocked by licence; new homes are not)

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **native files (their simulator loads the graph and images)**.

1. Build or film a home; 2. place viewpoints on a 2 m grid of free floor in `sandbox.run`; 3. render six cube faces a viewpoint in Blender (`blender.render` items); 4. write connectivity JSON from line-of-sight tests; 5. sample shortest paths and have a model write instructions from the object ids seen along each path.

## Checks

Train-free check: a shortest-path oracle reaches 100% on the exported graph; then evaluate one published VLN model zero-shot and compare its success on generated homes with its val-unseen figure, expecting a drop explained by the look.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (7,189 paths, 21,567 instructions), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite.** Room-to-Room (R2R) and Matterport3D Simulator cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/peteanderson80/Matterport3DSimulator
- Paper: https://arxiv.org/abs/1711.07280
- Licence of code: MIT
- Licence of assets: Matterport3D terms of use (non-commercial research)
- Licence of data: with repo
- Files read: `tasks/R2R/env.py`; `connectivity/README.md`; `src/lib/NavGraph.cpp`

## Not available yet

- Panorama graph exporter: viewpoints, connectivity JSON and skybox renders of a home (format exporter, S; Blender equirectangular camera; Matterport3DSimulator (MIT))
- Matterport-derived scans (MP3D, HM3D) and HSSD are non-commercial: replace with own homes (licence, M; real2sim + splat.train for filmed rooms; ReplicaCAD (CC-BY-4.0); generated houses)
- Semantic annotation of produced homes: category, room, receptacle surfaces, segmentation ids (asset source, S; MuJoCo segmentation render; object ids from the builder)

What it needs, in one line: room-scale scenes, navmesh and fast rendering; object-state logic

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
