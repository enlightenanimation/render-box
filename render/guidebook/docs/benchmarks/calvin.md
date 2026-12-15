---
name: calvin
title: CALVIN
description: The long-horizon language benchmark (Freiburg, 2021, MIT, 1,010 stars): a Franka at a play table with a drawer, a sliding door, a switch, a button, a light and three blocks; 34 tasks; four table variants A to D.
aliases: long-horizon language
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); MIT in calvin_env (hand-made URDF table and blocks) (assets); dataset released for research (MIT repo; no separate data licence) (data)
---
# CALVIN

## What it measures

The long-horizon language benchmark (Freiburg, 2021, MIT, 1,010 stars): a Franka at a play table with a drawer, a sliding door, a switch, a button, a light and three blocks; 34 tasks; four table variants A to D. The headline number is how many of five chained instructions succeed in a row over 1,000 sequences, training on A, B, C and testing on D. Engine: PyBullet.

- **Tasks:** 34
- **Success check:** calvin_env/envs/tasks.py compares start and end sim-state info against task entries in conf/callbacks/rollout/tasks/new_playtable_tasks.yaml; score is 1..5 chained instructions over 1,000 sequences
- **Observations:** static + gripper RGB-D, tactile, proprio
- **Actions:** 7-D relative or absolute Cartesian + gripper
- **Language instructions:** yes
- **Demonstrations:** ~24 h teleoperated play, 1% language-labelled, npz frames

## Environment

- **Engine:** PyBullet
- **Scenes:** 4 tables (A,B,C,D)
- **Objects:** 3 blocks + drawer, slider, switch, button, light
- **Robots:** Franka Panda
- **Definition files:** Hydra YAML: conf/scene/calvin_scene_A.yaml (URDF table with joints, buttons, switches, lights; movable objects with surfaces) + conf/robot + conf/cameras; PlayTableScene loads them
- **Assets come from:** hand-made

All in Hydra YAML in the companion repository `mees/calvin_env`:
- Scene: `conf/scene/calvin_scene_A.yaml` names the scene class, robot base pose and start joints, named `surfaces` (boxes where blocks may spawn), `fixed_objects` (a table URDF with its joints, buttons, switches and lights and what each controls) and `movable_objects` (block URDFs with start poses).
- Robot and cameras: `conf/robot/panda*.yaml`, `conf/cameras/*.yaml` (static, gripper, tactile).
- Code: `calvin_env/scene/play_table_scene.py`, objects in `calvin_env/scene/objects/{door,button,switch,light,movable_object}.py`, environment `calvin_env/envs/play_table_env.py`.
- Tasks and success: `calvin_models/conf/callbacks/rollout/tasks/new_playtable_tasks.yaml` maps each task name to a checker and arguments (`rotate_object block_red -60`, `move_door_rel base__slide 0.15`); `calvin_env/envs/tasks.py` compares the state at the start and end of a segment.
- Language: `conf/annotations/new_playtable.yaml`.

Hand-made URDF and meshes in the repository, MIT. About 24 hours of teleoperated play data.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files* are close (URDF plus YAML); *equivalent tasks* work now.
1. `cad.build` the table with slider, drawer, button and switch joints; `mesh.collision`.
2. Equivalent: one MJCF with a Menagerie Franka; `physics.run` to check joint ranges.
3. Task table: reuse CALVIN's YAML unchanged; a 100-line checker compares two saved states (`physics.measure` on the trace) for rotation, push, lift, door and light effects.
4. Lights are state, not physics: a small rule from button and switch joint positions.
5. New tables (an E, F, G) come from changing colours and positions; the five-task chains are hidden instances.

### Worked example: CALVIN `open_drawer` (environment D) as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie franka_emika_panda` (Apache-2.0) into `env/assets/robots/franka_emika_panda/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 240, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 1 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.npz`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

#### Controller

Today: `{"type": "joint_position", "normalized": true}` on the carried model's actuators. Original: 7-D end-effector action (absolute or relative pose, gripper) at 30 Hz on PyBullet (240 Hz).

#### Covers

the task table's line `open_drawer: [move_door_rel, 'base__drawer', 0.12]`: the drawer joint must move 0.12 m from where the segment began; 360 steps a sub-task at 30 Hz; three phrasings of the instruction.

#### Leaves out

the headline protocol (1,000 chains of five instructions, each starting where the last ended: five packages run in one session, scored 0 to 5); the start states, which come from the play data; the other 33 tasks; the door, switch, button and light; PyBullet's contact model; the tactile and depth channels.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/calvin/`.

## Checks

Evaluate a public ABC-to-D checkpoint (for example the released baseline or a later open one) on the 1,000 five-task chains in our D table: average chain length within 0.3 of the published figure, and per-task checker agreement above 98% on 200 recorded play segments.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (~24 h teleoperated play, 1% language-labelled, npz frames), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite.** CALVIN cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/mees/calvin
- Paper: arxiv.org/abs/2112.03227
- Licence of code: MIT
- Licence of assets: MIT in calvin_env (hand-made URDF table and blocks)
- Licence of data: dataset released for research (MIT repo; no separate data licence)
- Files read: `calvin_env:conf/scene/calvin_scene_A.yaml`; `calvin_models/conf/callbacks/rollout/tasks/new_playtable_tasks.yaml`; `calvin_env:calvin_env/envs/tasks.py`

## Not available yet

- A URDF writer from MJCF so `PlayTableScene` loads our table.
- PyBullet in a harness image to prove it.
- Play data: teleoperation or a scripted player.

- Closed-loop rollouts at volume: `physics.control` is one call a step and one world a session; `physics.batch` holds `ctrl` constant.

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
