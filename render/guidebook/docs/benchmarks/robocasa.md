---
name: robocasa
title: RoboCasa / RoboCasa365
description: The large kitchen benchmark (UT Austin and NVIDIA; code MIT, assets and data CC BY 4.0; 1,912 stars).
aliases: kitchen, generative assets, robocasa
systems: fixed-base-arm-and-gripper, bimanual-and-mobile-manipulator, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); CC BY 4.0 (objects from Objaverse and AI generation; kitchens hand-built) (assets); CC BY 4.0 (data)
---
# RoboCasa / RoboCasa365

## What it measures

The large kitchen benchmark (UT Austin and NVIDIA; code MIT, assets and data CC BY 4.0; 1,912 stars). RoboCasa365 (February 2026): 365 tasks, 2,500+ kitchen scenes, 3,200+ objects, 2,200+ hours of demonstrations, a public leaderboard with an agentic track since October 2026. MuJoCo through robosuite.

- **Tasks:** 365
- **Success check:** _check_success per task class using object-utility predicates (robocasa/utils/object_utils.py) and fixture state (is_open)
- **Observations:** 3 RGB cameras + proprio
- **Actions:** OSC pose + base + torso
- **Language instructions:** yes
- **Demonstrations:** 2,200+ hours; human teleop + MimicGen, LeRobot/HDF5

## Environment

- **Engine:** MuJoCo (robosuite)
- **Scenes:** 2,500+ kitchens (60 layouts x 60 styles in repo)
- **Objects:** 3,200+
- **Robots:** Panda on mobile base, GR1, others via robosuite
- **Definition files:** Kitchen base (environments/kitchen/kitchen.py); task class per file in kitchen/atomic and kitchen/composite with _setup_kitchen_references, _get_obj_cfgs (placement dicts), get_ep_meta (language), _check_success; layouts and styles as YAML in models/assets/scenes/; fixtures in models/fixtures/*.py; object registry in models/objects/kitchen_objects.py
- **Assets come from:** generated + Objaverse + hand-made fixtures

- Base: `robocasa/environments/kitchen/kitchen.py` (`Kitchen`).
- Task: one class per file in `environments/kitchen/atomic/` (15 files of skills: doors, drawers, pick-place, stove, sink, microwave, coffee, navigate) and `environments/kitchen/composite/` (362 files). A task implements `_setup_kitchen_references` (which fixture), `_get_obj_cfgs` (a list of dicts: object group, graspable, placement on a fixture with size and position), `get_ep_meta` (the language line), `_setup_scene` and `_check_success` (fixture state such as `is_open`, or helpers in `utils/object_utils.py`).
- Scene: YAML. `models/assets/scenes/kitchen_layouts/{train,test}/layoutNNN.yaml` lists walls, floor, counters, cabinets and appliances with size and position; `kitchen_styles/.../styleNNN.yaml` picks textures and fixture models. 60 of each in the repository; the rest are downloaded.
- Fixtures: Python classes in `models/fixtures/*.py` over MJCF; templates in `utils/model_zoo/{object,fixture}_template.xml`. Object registry: `models/objects/kitchen_objects.py`.

Objects from Objaverse and from text-to-3D generation; kitchens and appliances hand-built; textures generated. About 10 GB by download script.

## Build it in Render Box

Verdict: **with small additions**. with small additions; scale is the real cost.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*.
1. Layout and style: a model writes the two YAML files; no geometry tool is needed for walls, counters and cabinets, which RoboCasa builds from sizes.
2. New object: Blender or `cad.build` → `mesh.collision` → MJCF from `object_template.xml`; add its entry to the object registry.
3. New appliance: `cad.build` with hinge and slide joints → fixture MJCF from `fixture_template.xml` plus a fixture class.
4. Task: a model writes the class (RoboCasa's own tasks were drafted with language models).
5. `physics.run` on the assembled scene; `physics.measure` for penetration.
6. Verifier: `_check_success` re-stated; export.

### Worked example: RoboCasa `PickPlaceCounterToCabinet` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie franka_emika_panda` (Apache-2.0) into `env/assets/robots/franka_emika_panda/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 500, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 50 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.npz`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

#### Controller

Today: `{"type": "joint_position", "normalized": true}` on the carried model's actuators. Original: PandaOmron: OSC arm (6), gripper (1), base (3), torso (1) and a mode switch, 12-D at 20 Hz.

#### Covers

`_check_success`: the object inside the cabinet and the gripper more than 0.25 m from it; the object's start region on the counter with a distractor; the instruction's form; 20 Hz.

#### Leaves out

the kitchen (10 layouts by 10 styles, drawn from YAML), the object set (Objaverse and generated meshes with mixed terms), the cabinet door (opened at reset in the original), the mobile base and torso, the second distractor inside the cabinet, the three camera views, the 100-demonstration sets.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/robocasa/`.

## Checks

For five atomic tasks, replay 50 human demonstrations each from stored states in a kitchen exported from our YAML and assets: success within 5 points of replay in RoboCasa's own kitchen of the same layout. Then the leaderboard's baseline policy on 50 episodes x 3 seeds.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (2,200+ hours; human teleop + MimicGen, LeRobot/HDF5), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with RoboCasa / RoboCasa365 installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/robocasa/robocasa
- Paper: arxiv.org/abs/2406.02523 ; arxiv.org/abs/2603.04356
- Licence of code: MIT
- Licence of assets: CC BY 4.0 (objects from Objaverse and AI generation; kitchens hand-built)
- Licence of data: CC BY 4.0
- Files read: `robocasa/environments/kitchen/atomic/kitchen_doors.py`; `robocasa/models/assets/scenes/kitchen_layouts/test/layout001.yaml`; `README.md`

## Not available yet

- robosuite and RoboCasa in a harness image, to assemble the kitchen and prove loading.
- Volume: thousands of open-licence kitchen objects and appliances with joints; one at a time is slow.
- Mobile base and whole-body controller parity for the action interface.
- Demonstration generation (MimicGen-style) for the training side.

- Closed-loop rollouts at volume: `physics.control` is one call a step and one world a session; `physics.batch` holds `ctrl` constant.

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
8. robosuite-family exporter: generated ManipulationEnv subclass over scene.xml, composite-controller config, robomimic ... (exporter, effort M)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
29. Suite runtime images outside the engine's interpreter (robosuite, LIBERO, ManiSkill, Meta-World each in its own venv) ... (verifier, effort M)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
