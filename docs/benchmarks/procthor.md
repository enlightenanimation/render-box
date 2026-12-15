---
name: procthor
title: ProcTHOR (ProcTHOR-10K)
description: A procedural generator of AI2-THOR houses: 10,000 released (ProcTHOR-10K), from 1,633 assets in 108 types, used to train navigation and manipulation agents at scale.
aliases: procedural houses, procthor
systems: bimanual-and-mobile-manipulator, wheeled-and-tracked-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, mapping-localisation-and-navigation
licence: Apache-2.0 (code); Apache-2.0 (THOR asset database) (assets); ProcTHOR-10K houses Apache-2.0 (allenai/prior) (data)
---
# ProcTHOR (ProcTHOR-10K)

## What it measures

A procedural generator of AI2-THOR houses: 10,000 released (ProcTHOR-10K), from 1,633 assets in 108 types, used to train navigation and manipulation agents at scale.

- **Tasks:** generator; used for ObjectNav, ArmPointNav, Rearrangement
- **Success check:** none of its own; tasks from AllenAct plugins
- **Observations:** as AI2-THOR
- **Actions:** as AI2-THOR
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Unity (AI2-THOR)
- **Scenes:** 10,000 released, unbounded
- **Objects:** 1,633 assets in 108 types
- **Robots:** LoCoBot, Stretch, ManipulaTHOR
- **Definition files:** house JSON (rooms as floor polygons, walls, doors, windows, objects with assetId/position/rotation/children, proceduralParameters) made by procthor/generation/*.py from room_specs.py and databases/*.json; loaded by AI2-THOR CreateHouse
- **Assets come from:** procedural

- Room specs: `procthor/generation/room_specs.py` (trees of Bedroom, Bathroom, Kitchen, LivingRoom with size ratios).
- Floor plan: `floorplan_generation.py`, `interior_boundaries.py`, then `doors.py`, `wall_objects.py`, `lights.py`, `materials.py`.
- Objects: `objects.py` places floor objects by rules in `databases/placement-annotations.json` (in corner, against wall, in middle) and groups in `databases/asset_groups/*.json` (chair with table, television with sofa); `small_objects.py` fills surfaces using `databases/receptacles.json`; `object_states.py` randomises open and dirty flags.
- Output: one house JSON (rooms as floor polygons, walls, doors, windows, objects with assetId, position, rotation, children, and proceduralParameters), validated by AI2-THOR on load.

Code, asset database and the 10K houses Apache-2.0.

## Build it in Render Box

Verdict: **with small additions**. with small additions (the house builder)

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **native files (house JSON over THOR asset ids) and equivalent MJCF houses**.

1. Port the generator as a `sandbox.run` script (pure Python, no Unity needed until validation). 2. Emit house JSON for THOR, or MJCF: walls and floors as box geoms, each asset from a MolmoSpaces THOR asset or a `cad.build` part with `mesh.collision` hulls. 3. `physics.run` drop test of every house; reject ones that interpenetrate. 4. Episodes as rows of start poses and target ids.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/procthor/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Generate 1,000 houses from the same room specs and compare distributions with ProcTHOR-10K: rooms a house, objects a room, navigable area, receptacle counts (two-sample tests); then load 100 of the JSON houses in AI2-THOR and require zero load errors.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** ProcTHOR (ProcTHOR-10K) cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/allenai/procthor
- Paper: https://arxiv.org/abs/2206.06994
- Licence of code: Apache-2.0
- Licence of assets: Apache-2.0 (THOR asset database)
- Licence of data: ProcTHOR-10K houses Apache-2.0 (allenai/prior)
- Files read: `procthor/generation/room_specs.py`; `procthor/generation/floorplan_generation.py`; `procthor/databases/placement-annotations.json`; `procthor/databases/receptacles.json`

## Not available yet

- Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement (asset source, M; ProcTHOR generation code (Apache-2.0); Infinigen Indoors (BSD-3-Clause))
- MolmoSpaces exporter: house MJCF with assets folder and benchmark episode JSON its evaluator loads (format exporter, S; molmospaces (Apache-2.0))
- Navmesh op for room-scale scenes: geodesic distance, reachable sampling, goal viewpoints, SPL (engine, M; Recast/Detour (zlib licence))
- Articulated furniture at home scale (fridge, cabinets, drawers, doors, microwave) with joint and handle annotations (asset source, M; cad.build part trees; MolmoSpaces converted THOR assets; Infinigen articulated generators (BSD-3-Clause))
- Fast rasteriser for thousands of egocentric frames a second in navigation training (scale, L; habitat-sim renderer (MIT); Madrona batch renderer)

What it needs, in one line: room-scale scenes, navmesh and fast rendering; object-state logic

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
22. Navmesh operation (Recast, zlib licence) over a room-scale scene, with geodesic distance and shortest paths for SPL (operation, effort M)
27. Household equivalent on MuJoCo, or ProcTHOR house JSON out using AI2-THOR's asset ids (exporter, effort L)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
