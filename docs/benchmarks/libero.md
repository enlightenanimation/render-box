---
name: libero
title: LIBERO
description: The default simulation benchmark for vision-language-action policies (UT Austin, 2023, MIT code, 2,611 stars on 13 Dec 2026).
aliases: lifelong / VLA eval
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); mixed, no asset licence file: Google Scanned Objects (CC BY 4.0), HOPE, TurboSquid models (TurboSquid terms, not redistributable as open) (assets); MIT repo; datasets on HF without separate licence (data)
---
# LIBERO

## What it measures

The default simulation benchmark for vision-language-action policies (UT Austin, 2023, MIT code, 2,611 stars on 13 Dec 2026). 130 language tasks in five suites: Spatial, Object, Goal and Long (10 each) and LIBERO-90. One Franka Panda, two cameras, 50 fixed start states and 50 human demonstrations a task. Runs on MuJoCo through robosuite 1.4.

- **Tasks:** 130
- **Success check:** BDDL (:goal) conjunction of predicates on/in/open/close/turnon/up, evaluated in BDDLBaseDomain._check_success via envs/predicates/base_predicates.py
- **Observations:** 2 RGB cameras (agentview, wrist) + proprio
- **Actions:** 7-D OSC pose delta + gripper
- **Language instructions:** yes
- **Demonstrations:** 50 teleop demos per task, HDF5 (robomimic form); 6,500 total

## Environment

- **Engine:** MuJoCo (robosuite 1.4)
- **Scenes:** ~20 scene layouts in 4 arenas (kitchen, living room, study, floor/table)
- **Objects:** ~75 object classes
- **Robots:** Franka Panda
- **Definition files:** one .bddl per task (regions, fixtures, objects, init, goal, language) + problem class (envs/problems/*.py) + arena XML (assets/scenes/*.xml) + object classes (envs/objects/*.py) + 50 saved MuJoCo states per task (init_files/*.pruned_init)
- **Assets come from:** scanned set + bought models + hand-made articulated

- Task file: `libero/libero/bddl_files/<suite>/<task>.bddl`. One text file holds `(:language ...)`, `(:regions ...)` (named rectangles on a fixture with x, y ranges and yaw), `(:fixtures ...)`, `(:objects ...)`, `(:obj_of_interest ...)`, `(:init ...)` and `(:goal (And ...))`.
- Success: `BDDLBaseDomain._check_success` (`envs/bddl_base_domain.py`) evaluates the goal through `envs/predicates/__init__.py`: `on`, `in`, `up`, `open`, `close`, `turnon`, `turnoff`.
- Scene: a problem class per room (`envs/problems/libero_kitchen_tabletop_manipulation.py` and five more) picks an arena (`envs/arenas/*.py`) and a scene file (`assets/scenes/*.xml`).
- Objects: a Python class per category in `envs/objects/{hope_objects,google_scanned_objects,turbosquid_objects,articulated_objects}.py`, each pointing at an MJCF folder under `assets/`.
- Resets: `init_files/<suite>/<task>.pruned_init`, a saved array of 50 full MuJoCo states; evaluation loads these, it does not sample.
- Suite membership: `benchmark/libero_suite_task_map.py`. Task authoring helper: `utils/bddl_generation_utils.py`.
- Interface: 7-number end-effector delta (robosuite OSC) plus gripper; `agentview` and wrist images.

Google Scanned Objects (CC BY 4.0), HOPE grocery models (NVIDIA, CC BY-SA style terms), bought TurboSquid models (not open; the repository has no asset licence file) and hand-made articulated fixtures (cabinet, microwave, stove, rack).

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*. LIBERO's own loader reads MJCF, which is what Render Box makes.
1. Write the task as BDDL text with a model; if it uses only LIBERO's categories and predicates, the file alone is a new loadable task.
2. New object: `cad.build` (or a Blender session) makes the mesh; `mesh.collision` makes the convex pieces; `material.synth` the texture; write an object MJCF in robosuite's layout (`<body name="object">`, bottom, top and horizontal-radius sites).
3. Prove physics: `physics.run` drops and settles the object in the scene; `physics.measure` with `measures: ["penetration"]`.
4. Register it: a ten-line Python class beside `hope_objects.py`, and the folder under `assets/`.
5. Verifier: the BDDL goal is the verifier; `render-box-robotics-export` packs the BDDL, assets and a `verify.py` that replays a submitted action file.
6. Start states: run LIBERO's reset 50 times and save the states (needs LIBERO itself, see below).

### Worked example: LIBERO-Goal "open the middle drawer of the cabinet" as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `cad.build` for each cabinet part when a real cabinet is wanted (carcass, three trays, handles; `size` and
   `solids` checked), then `mesh.collision {scale: 0.001}` a part; paste each `collision.xml`'s asset and geom
   lines into `scene.xml` under the matching body. This example skips it and uses boxes.
2. `sandbox.run {runtime: bash}`: a script on `/opt/tools/gfx/bin/python` reads the Panda and PandaGripper MJCF
   from the image's robosuite assets and writes `env/robot_panda.xml` with the base at the table edge.
3. `world_create` with `env/*`, `ale/task.json`, `ale/instruction.md` (the two instructions and "write
   `/home/user/submission/policy.py`"), `hidden/success.json`, `hidden/verify.py`, `solution/solve.sh`.
4. `physics.run {model: env/scene.xml, steps: 1000, measures: [penetration, energy, limits, speed], frames: 4,
   cameras: [agentview]}`: nothing explodes, drawers stay shut under gravity, the picture matches the task.
5. `sandbox.run`: sample `reset.json` (seed 0), reject penetrating draws, step `settle_steps`, keep 50 stable
   states as `hidden/episodes.npz` (`states` [50, nq + nv]); check success is false on all 50.
6. `physics.control` session on `scene.xml`: `reset`, `qpos`/`qvel` from row 0, torque `ctrl` for a few steps,
   `frames: true`: the observation keys and the agentview picture a policy would get.
7. `sandbox.run`: the oracle `solution/policy.py` (reach the middle handle, close, pull 0.16 m along the drawer
   axis) scored by `hidden/verify.py`: empty submission 0, oracle 1.
8. Hidden instances `i0..i3` as forks that change files: another cabinet yaw, a heavier drawer
   (`physics.fit`-style damping), distractors swapped. `world_export`, `render ale export`, `render ale lint`.

#### Covers

The task's objects, fixture and named regions; the BDDL's placement ranges and cabinet yaw; the goal `Open` with
the suite's own threshold (drawer joint below −0.14 m); table size and height; controller gains and limits;
20 Hz control; 50 frozen evaluation states; two camera names at 128×128.

#### Leaves out

The original meshes and textures (LIBERO's scanned objects carry their own licences; these are stand-ins); the
other fixtures in this scene (stove, wine rack: add as bodies the same way); the full `OSC_POSE` (orientation
control and robosuite's exact torque law; the verifier's controller is position-only and marked); the wrist
camera's pose; LIBERO's 50 human demonstrations; loading by LIBERO's own code (that is the exporter in
the build list: this package's `task.json`, `reset.json` and `success.json` map onto its BDDL line for line).

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/libero/`.

## Checks

Replay LIBERO's own 50 demonstrations a task open-loop from their saved start states in our copy of the scene: the fraction that still satisfies the goal should be within 5 points of replay in LIBERO itself (about 100% there). Then a public OpenVLA-OFT or pi0 LIBERO checkpoint on 500 episodes a suite (10 tasks x 50 states), 3 seeds: same within 3 points of the published suite score.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (50 teleop demos per task, HDF5 (robomimic form); 6,500 total), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with LIBERO installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/Lifelong-Robot-Learning/LIBERO
- Paper: arxiv.org/abs/2306.03310
- Licence of code: MIT
- Licence of assets: mixed, no asset licence file: Google Scanned Objects (CC BY 4.0), HOPE, TurboSquid models (TurboSquid terms, not redistributable as open)
- Licence of data: MIT repo; datasets on HF without separate licence
- Files read: `libero/libero/bddl_files/libero_goal/open_the_middle_drawer_of_the_cabinet.bddl`; `libero/libero/envs/bddl_base_domain.py`; `libero/libero/envs/predicates/__init__.py`

## Not available yet

- No operation runs LIBERO or robosuite, so "their code loads our files" cannot be proved inside Render Box.
- No exporter writes robosuite-layout object MJCF plus the registering class.
- `.pruned_init` states depend on robosuite's assembled model order; they must be written by their loader.
- Open replacements for the TurboSquid objects are needed for a fully open copy.
- 50 demonstrations a task need a scripted expert or teleoperation.

- Closed-loop rollouts at volume: `physics.control` is one call a step and one world a session; `physics.batch` holds `ctrl` constant.

What it needs, in one line: Harness image holding robosuite, LIBERO, Meta-World, Gymnasium-Robotics, dm_control to import-test emitted files and write start states; Exporter: robosuite-layout object MJCF plus registering class and BDDL task file from a Render Box world

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
8. robosuite-family exporter: generated ManipulationEnv subclass over scene.xml, composite-controller config, robomimic ... (exporter, effort M)
9. LIBERO exporter: .bddl from task, reset regions and predicate; .pruned_init from episodes.npz; object and fixture class ... (exporter, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
29. Suite runtime images outside the engine's interpreter (robosuite, LIBERO, ManiSkill, Meta-World each in its own venv) ... (verifier, effort M)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
