---
name: aloha-sim-act
title: ALOHA sim (ACT) / gym-aloha
description: The two simulated bimanual tasks from the ACT paper, cube transfer and peg insertion, with two ViperX 300s arms (Stanford, 2023; tonyzhaozh/act MIT, 2,371 stars; packaged as huggingface/gym-aloha, Apache-2.0).
aliases: aloha sim act, bimanual ALOHA
systems: fixed-base-arm-and-gripper, bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (gym-aloha), MIT (act) (code); in repo (ViperX MJCF) (assets); HF lerobot/aloha_sim_* sets, MIT (data)
---
# ALOHA sim (ACT) / gym-aloha

## What it measures

The two simulated bimanual tasks from the ACT paper, cube transfer and peg insertion, with two ViperX 300s arms (Stanford, 2023; `tonyzhaozh/act` MIT, 2,371 stars; packaged as `huggingface/gym-aloha`, Apache-2.0). The standard first test of a bimanual imitation policy. MuJoCo.

- **Tasks:** 2
- **Success check:** staged reward 0..4 from contact pairs (touch, lift, transfer / insert); success = max reward (gym_aloha/tasks/sim.py)
- **Observations:** top RGB + 14-D qpos
- **Actions:** 14-D joint position
- **Language instructions:** no
- **Demonstrations:** 50 scripted + 50 human per task

## Environment

- **Engine:** MuJoCo (dm_control)
- **Scenes:** 1 table
- **Objects:** cube; peg+socket
- **Robots:** bimanual ViperX 300s (ALOHA)
- **Definition files:** gym_aloha/assets/bimanual_viperx_{transfer_cube,insertion}.xml + task classes in gym_aloha/tasks/sim.py with sampled box/peg pose in gym_aloha/utils.py
- **Assets come from:** hand-made

`gym_aloha/assets/bimanual_viperx_{transfer_cube,insertion}.xml` (plus end-effector-controlled variants), task classes in `gym_aloha/tasks/sim.py`, object pose sampling in `gym_aloha/utils.py`, environment in `gym_aloha/env.py`. Reward is staged 0 to 4 from named contact pairs (gripper touches cube, cube off table, other gripper touches, transferred); success is the top stage. Observations: a top camera and 14 joint positions; actions: 14 joint targets.

Hand-made MJCF in the repository.

## Build it in Render Box

Verdict: **today**. today.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*: swap or add an MJCF and a 40-line task class.
1. New object pair with `cad.build`; `mesh.collision`.
2. Copy the scene MJCF, replace the object bodies, keep geom names used by the contact test.
3. `physics.run`, then `physics.measure` with contacts to read the staged reward from the trace.
4. Verifier: the stage reached. Variants as forks.

Google DeepMind's newer `aloha_sim` (20 tasks, ALOHA 2, YCB objects, Apache-2.0) follows the same shape and is covered by the same steps.

### Worked example: ALOHA sim (ACT) `AlohaTransferCube-v0` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie aloha` (BSD-3-Clause) into `env/assets/robots/aloha/` with its meshes.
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

Today: `{"type": "joint_position", "normalized": false}` on the carried model's actuators. Original: 14-D absolute joint positions (6 joints and one normalised gripper an arm) at 50 Hz (DT 0.02).

#### Covers

the cube start box (x 0 to 0.2, y 0.4 to 0.6, z 0.05, fixed orientation); the last reward stage as success (cube touching the left gripper and not the table, reward 4 of 4); 400 steps at 50 Hz; absolute joint targets.

#### Leaves out

the staged reward 1 to 3 (right gripper touches, lifts, left gripper touches: three more contact predicates); the gripper's normalisation (0.01844 closed to 0.058 open); the end-effector-controlled variant used to script demonstrations; the insertion task; the exact camera.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/aloha-sim-act/`.

## Checks

Replay the 50 scripted demonstrations a task: stage reward sequence equal; then the public ACT checkpoint on 50 episodes x 3 seeds within 5 points of its reported success.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (the suite ships a scripted or planned solution to follow). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (50 scripted + 50 human per task), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with ALOHA sim (ACT) / gym-aloha installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/huggingface/gym-aloha
- Paper: arxiv.org/abs/2304.13705
- Licence of code: Apache-2.0 (gym-aloha), MIT (act)
- Licence of assets: in repo (ViperX MJCF)
- Licence of data: HF lerobot/aloha_sim_* sets, MIT
- Files read: `gym_aloha/tasks/sim.py`; `gym_aloha/assets/bimanual_viperx_transfer_cube.xml`

## Not available yet

- A scripted or teleoperated source for the 50 demonstrations a task.

- Closed-loop rollouts at volume: `physics.control` is one call a step and one world a session; `physics.batch` holds `ctrl` constant.

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
