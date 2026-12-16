---
name: robotwin
title: RoboTwin 2.0
description: The leading bimanual benchmark (HKU, SJTU, AgileX and others, 2025; MIT; 3,121 stars; public leaderboard).
aliases: bimanual, generated data, robotwin
systems: fixed-base-arm-and-gripper, bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); RoboTwin-OD 731 objects / 147 categories: generated (Rodin), Objaverse, PartNet-Mobility; mixed terms, downloaded from HF (assets); HF dataset TianxingChen/RoboTwin2.0, MIT stated (data)
---
# RoboTwin 2.0

## What it measures

The leading bimanual benchmark (HKU, SJTU, AgileX and others, 2025; MIT; 3,121 stars; public leaderboard). 50 dual-arm tasks, five embodiments, 731 objects in 147 categories (RoboTwin-OD), strong domain randomisation (clutter, texture, light, table height, language), 100,000+ scripted trajectories. Engine: SAPIEN, with cuRobo for planning.

- **Tasks:** 50
- **Success check:** check_success() method in each envs/<task>.py
- **Observations:** multi-view RGB-D + proprio
- **Actions:** dual-arm joint or end-effector
- **Language instructions:** yes
- **Demonstrations:** 100K+ scripted trajectories, HDF5

## Environment

- **Engine:** SAPIEN (+ cuRobo planner)
- **Scenes:** 1 table with clutter, texture, light, height randomisation
- **Objects:** 731
- **Robots:** Aloha-AgileX, ARX-X5, Franka, Piper, UR5 (5 embodiments)
- **Definition files:** envs/<task>.py subclass of Base_Task: load_actors (create_actor by modelname + rand_pose), play_once (scripted expert via grasp_actor/place_actor), check_success; task_config/*.yml for domain randomisation and embodiment; description/task_instruction/*.json language templates; objects_description JSON
- **Assets come from:** generated + Objaverse + PartNet-Mobility

- One class per task: `envs/<task>.py`, a subclass of `Base_Task` (`envs/_base_task.py`). `load_actors` places objects with `create_actor(modelname="020_hammer", model_id=0, convex=True)` and `rand_pose(xlim, ylim, zlim, rotate_lim)`, and marks `prohibited_area`s; `play_once` is the scripted expert written with a small skill API (`grasp_actor`, `place_actor`, `move_by_displacement`, functional and contact points on each object); `check_success` is the success test.
- Config: `task_config/*.yml` (randomisation switches, embodiment pair, cameras, episode count).
- Language: `description/task_instruction/<task>.json` templates and `description/objects_description/` (567 files) of per-object phrases.
- Objects carry annotations: grasp points, functional points, orientation axes.

RoboTwin-OD: generated meshes (image-to-3D), Objaverse and PartNet-Mobility items, downloaded from Hugging Face; mixed terms. cuRobo is under NVIDIA's non-commercial licence.

## Build it in Render Box

Verdict: **with small additions**. with small additions (equivalent tasks); needs an engine for leaderboard-comparable scores.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks* on MuJoCo.
1. Dual-arm rig: Menagerie ALOHA or two Pandas in one MJCF.
2. Objects: `cad.build` or Blender, `mesh.collision`, plus a JSON of grasp and functional points (sites in the MJCF).
3. Task: `rand_pose` ranges become the reset distribution; `check_success` becomes the verifier over body and site poses.
4. Randomisation: forks with other textures (`material.synth`), lights, table height and clutter.
5. `physics.run` and `physics.measure`; `physics.batch` for many seeds.
6. Instruction templates carry over as text.

### Worked example: RoboTwin 2.0 `handover_block` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie aloha` (BSD-3-Clause) into `env/assets/robots/aloha/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 250, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 100 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.npz`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

#### Controller

Today: `{"type": "joint_position", "normalized": false}` on the carried model's actuators. Original: 14-D joint positions (6 joints and a gripper an arm); `ee` pose control is the other action type.

#### Covers

`load_actors` (block half-size 0.03 x 0.03 x 0.1, start x -0.25 to -0.05, y 0 to 0.25, yaw +-0.2 rad; pad half-size 0.05 x 0.05 x 0.005, x 0.1 to 0.25, y 0.15 to 0.2) and `check_success` (the block's functional point within 0.03 m in x and y and 0.01 m in z of the pad's, right gripper open).

#### Leaves out

domain randomisation, which is the benchmark's point (clutter from 731 objects, table height, textures, light, language templates: forks and rows over this package); the five embodiment pairs; `play_once` (the scripted expert built on a motion planner); the 50-task list; wrist cameras.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/robotwin/`.

## Checks

Run the scripted expert (play_once) on 100 seeds a task in both; then a public leaderboard baseline (ACT or DP checkpoint) on 100 episodes for five tasks: within 10 points, ranking of tasks preserved.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (the suite ships a scripted or planned solution to follow). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (100K+ scripted trajectories, HDF5), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite.** RoboTwin 2.0 cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/RoboTwin-Platform/RoboTwin
- Paper: arxiv.org/abs/2506.18088
- Licence of code: MIT
- Licence of assets: RoboTwin-OD 731 objects / 147 categories: generated (Rodin), Objaverse, PartNet-Mobility; mixed terms, downloaded from HF
- Licence of data: HF dataset TianxingChen/RoboTwin2.0, MIT stated
- Files read: `envs/beat_block_hammer.py`; `description/task_instruction`; `README.md`

## Not available yet

- SAPIEN is not run; their class cannot load our scene without a URDF or MJCF asset path and their loader.
- A scripted bimanual expert: inverse kinematics and planning under an open licence (cuRobo is not).
- An annotated open object set at the hundreds scale.
- Multi-camera pictures per step.

- Closed-loop rollouts at volume: `physics.control` is one call a step and one world a session; `physics.batch` holds `ctrl` constant.

What it needs, in one line: Scripted expert for demonstrations: waypoint and grasp skills with collision-free planning under an open licence

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
21. ManiSkill exporter: generated BaseEnv (_load_scene, _initialize_episode, evaluate) with register_env from the package (exporter, effort M)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
