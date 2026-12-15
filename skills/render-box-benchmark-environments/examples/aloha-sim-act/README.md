# Example: ALOHA sim (ACT) `AlohaTransferCube-v0` as a Render Box environment package

Source read: `gym_aloha/tasks/sim.py`, `utils.py`, `constants.py` (huggingface/gym-aloha, Apache-2.0). Written, not run. Made by `examples/the generator (one table for eleven suites);
`hidden/verify.py` is the same generated file in each and reads only the package.

## Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie aloha` (BSD-3-Clause) into `env/assets/robots/aloha/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 500, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 50 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.json`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

## Controller

Today: `{"type": "joint_position", "normalized": false}` on the carried model's actuators. Original: 14-D absolute joint positions (6 joints and one normalised gripper an arm) at 50 Hz (DT 0.02).

## Covers

the cube start box (x 0 to 0.2, y 0.4 to 0.6, z 0.05, fixed orientation); the last reward stage as success (cube touching the left gripper and not the table, reward 4 of 4); 400 steps at 50 Hz; absolute joint targets.

## Leaves out

the staged reward 1 to 3 (right gripper touches, lifts, left gripper touches: three more contact predicates); the gripper's normalisation (0.01844 closed to 0.058 open); the end-effector-controlled variant used to script demonstrations; the insertion task; the exact camera.

## What this taught the package form

Contact atoms need name patterns: the original names one finger geom, a carried model names it otherwise.

## Unverified

- contact name `a_left/*` (Menagerie body names under the prefix)
- the gripper column's scale
- that the left gripper is the receiving one in the carried model's frame
