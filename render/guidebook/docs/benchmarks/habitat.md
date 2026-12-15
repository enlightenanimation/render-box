---
name: habitat
title: Habitat 2.0/3.0 (Home Assistant Benchmark, rearrangement, social navigation)
description: Meta's embodied platform: navigation tasks (PointNav, ObjectNav, ImageNav, VLN, EQA), rearrangement and the Home Assistant Benchmark (TidyHouse, PrepareGroceries, SetTable), and Habitat 3.0 social navigation and rearrangement with a humanoi
aliases: embodied navigation and rearrangement, habitat
systems: bimanual-and-mobile-manipulator, humanoid, articulated-objects-and-furniture, wheeled-and-tracked-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: MIT (code); ReplicaCAD CC-BY-4.0; HSSD CC-BY-NC-4.0; HM3D Matterport academic terms; MP3D terms of use; YCB CC-BY-4.0 (assets); episode files follow their scene set (data)
---
# Habitat 2.0/3.0 (Home Assistant Benchmark, rearrangement, social navigation)

## What it measures

Meta's embodied platform: navigation tasks (PointNav, ObjectNav, ImageNav, VLN, EQA), rearrangement and the Home Assistant Benchmark (TidyHouse, PrepareGroceries, SetTable), and Habitat 3.0 social navigation and rearrangement with a humanoid. Scenes: ReplicaCAD 105 layouts, HSSD 211, HM3D 1,000, MP3D 90.

- **Tasks:** >=10 task families (PointNav, ObjectNav, ImageNav, InstanceImageNav, VLN, EQA, Rearrange, HAB TidyHouse/PrepareGroceries/SetTable, SocialNav, SocialRearrange)
- **Success check:** measures in habitat/tasks/rearrange/rearrange_sensors.py and tasks/nav/nav.py (distance to goal, SPL); composite tasks by PDDL goal expressions: tasks/rearrange/multi_task/pddl_domain.py, pddl_predicate.py and config/habitat/task/rearrange/pddl/*.yaml
- **Observations:** RGB-D, GPS+compass, joint state, object and goal sensors
- **Actions:** discrete nav steps or base velocity + arm joint/EE + suction grasp
- **Language instructions:** yes
- **Demonstrations:** none shipped; shortest-path and skill oracles

## Environment

- **Engine:** Habitat-Sim (Bullet for rigid and articulated bodies; humans kinematic)
- **Scenes:** ReplicaCAD 105 layouts, HSSD 211, HM3D 1,000, MP3D 90
- **Objects:** YCB 21 used in HAB; HSSD ~18k object models
- **Robots:** Fetch, Spot, Stretch, humanoid avatar
- **Definition files:** scene_instance.json + stage/object config JSON + URDF articulated furniture + navmesh; episodes .json.gz (RearrangeEpisode: scene_id, rigid_objs, ao_states, targets) made by datasets/rearrange/rearrange_generator.py; Hydra configs in config/benchmark/**
- **Assets come from:** scanned set (HM3D, MP3D, Gibson) and hand-made (ReplicaCAD, HSSD)

- Scene: `*.scene_instance.json` (stage, object instances, articulated instances, navmesh), stage and object `*_config.json`, URDF for articulated furniture, a `.navmesh`.
- Episodes: `.json.gz` of RearrangeEpisode (scene_id, rigid_objs with transforms, ao_states, targets, goal receptacles), sampled by `habitat/datasets/rearrange/rearrange_generator.py` with receptacle regions and navmesh checks.
- Task and measures: `habitat/tasks/rearrange/rearrange_task.py`, `rearrange_sensors.py`; navigation in `tasks/nav/nav.py` (distance to goal, success, SPL).
- Goal language: PDDL-like YAML, domain in `tasks/rearrange/multi_task/domain_configs/replica_cad.yaml`, problems in `config/habitat/task/rearrange/pddl/*.yaml`, evaluated by `multi_task/pddl_predicate.py`.
- Interface: Hydra configs under `config/benchmark/**`; grasping is a suction snap, humanoids are kinematic.

Code MIT. ReplicaCAD CC-BY-4.0 and YCB CC-BY-4.0 are open; HSSD is CC-BY-NC-4.0; HM3D and MP3D carry Matterport's academic terms.

## Build it in Render Box

Verdict: **with small additions**. with small additions (navmesh op and the Habitat exporter)

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **native files (habitat-sim is MIT and loads GLB, URDF and JSON) once a navmesh can be made; equivalent tasks until then**.

1. Write the house: rooms and fixtures as MJCF in a world (hand-written today; no builder op). 2. Objects: `cad.build` for boxy furniture and containers, Blender for organic shapes, each through `mesh.collision`; drawers and doors are hand-written hinge and slide joints. 3. A filmed room instead: `video.camera_solve` -> `image.geometry` -> `real2sim.reconstruct` -> `real2sim.fit_pose`. 4. `physics.run` for a stability check, `physics.control` session for the agent loop with camera frames. 5. Native route: export stage and objects as GLB (Blender), furniture as URDF, write the JSON configs and episode file by a `sandbox.run` script; the navmesh is the missing piece. 6. Equivalent route: the same episode list as `hidden/episodes.npz`, PDDL goals grounded on MuJoCo state in the verifier.

### Worked example: a Habitat one-object rearrangement episode as a package and as native files

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `sandbox.run`: write `env/robot_stretch.xml` from a Menagerie Stretch MJCF passed as an input (the image carries robosuite arms only).
2. `cad.build` for each real fixture or container when wanted, then `mesh.collision`; this example uses box primitives.
3. `world_create` with `env/*`, `ale/task.json`, `ale/instruction.md`, `hidden/*`, `solution/solve.sh`.
4. `physics.run {model: env/scene.xml, steps: 1000, measures: [penetration, energy, speed], frames: 4, cameras: [overview]}`: the home is stable and looks right.
5. `sandbox.run`: sample `env/reset.json`, reject penetrating draws, settle, keep 50 states as `hidden/episodes.npz`; check success is false on all.
6. `physics.control` session: reset to row 0, a few steps, `frames: true` from the robot's head camera.
7. `sandbox.run`: oracle policy scored by `hidden/verify.py` (empty 0, oracle 1); `world_export`, `render ale export`, `render ale lint`.
8. Native route (needs two things Render Box lacks): Blender exports each body as GLB; a navmesh; then `native/*.json` are written by `sandbox.run` and loaded by habitat-sim (MIT) in a suite runtime image.

#### Covers

The episode as Habitat means it: a start object pose drawn on a receptacle, a goal pose on another, a robot start on free floor, success as object within a radius of the goal and released. The same episode in both forms.

#### Leaves out

The navmesh (start sampling, geodesic distance, SPL), Habitat's suction grasp, its Fetch robot, the articulated fridge and drawers of ReplicaCAD (`ao_states` empty here), sensors beyond one RGB-D camera, and the composite PDDL tasks with several objects.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/habitat/`.

## Checks

Load an exported home in habitat-sim, run its shortest-path follower on 100 PointNav episodes and require success 1.0 and SPL within 0.02 of the geodesic optimum; for rearrangement, replay HAB's oracle skill sequence on 50 TidyHouse-style episodes and compare the PDDL goal result with ours.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (the suite ships a scripted or planned solution to follow). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** Habitat 2.0/3.0 (Home Assistant Benchmark, rearrangement, social navigation) cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/facebookresearch/habitat-lab
- Paper: https://arxiv.org/abs/2106.14405
- Licence of code: MIT
- Licence of assets: ReplicaCAD CC-BY-4.0; HSSD CC-BY-NC-4.0; HM3D Matterport academic terms; MP3D terms of use; YCB CC-BY-4.0
- Licence of data: episode files follow their scene set
- Files read: `habitat-lab/habitat/tasks/rearrange/multi_task/pddl_domain.py`; `habitat-lab/habitat/datasets/rearrange/rearrange_generator.py`; `habitat-lab/habitat/config/habitat/task/rearrange/pddl/tidy_house.yaml`

## Not available yet

- Habitat exporter: scene dataset config, GLB stage and objects, URDF furniture, navmesh, episodes.json.gz (format exporter, L; habitat-sim and habitat-lab (MIT))
- Navmesh op for room-scale scenes: geodesic distance, reachable sampling, goal viewpoints, SPL (engine, M; Recast/Detour (zlib licence))
- Fast rasteriser for thousands of egocentric frames a second in navigation training (scale, L; habitat-sim renderer (MIT); Madrona batch renderer)
- Semantic annotation of produced homes: category, room, receptacle surfaces, segmentation ids (asset source, S; MuJoCo segmentation render; object ids from the builder)
- Animated human avatars inside the simulated home as partners or obstacles (engine, M; human.build + motion.match figures replayed as MuJoCo mocap bodies)
- Matterport-derived scans (MP3D, HM3D) and HSSD are non-commercial: replace with own homes (licence, M; real2sim + splat.train for filmed rooms; ReplicaCAD (CC-BY-4.0); generated houses)
- Checked mobile manipulators as MJCF with base, arm and grasp controllers: Stretch, Fetch, Spot arm, Tiago, R1 (asset source, S; MuJoCo Menagerie (per-model open licences))

What it needs, in one line: road network, traffic agents and driving sensors (or log replay); MuJoCo has no road-scale world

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
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
22. Navmesh operation (Recast, zlib licence) over a room-scale scene, with geodesic distance and shortest paths for SPL (operation, effort M)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
