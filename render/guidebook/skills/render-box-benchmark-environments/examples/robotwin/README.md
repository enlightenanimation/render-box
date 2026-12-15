# Example: RoboTwin 2.0 `handover_block` as a Render Box environment package

Source read: `envs/handover_block.py`, `envs/_base_task.py` (RoboTwin-Platform/RoboTwin, MIT). Written, not run. Made by `examples/the generator (one table for eleven suites);
`hidden/verify.py` is the same generated file in each and reads only the package.

## Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie aloha` (BSD-3-Clause) into `env/assets/robots/aloha/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 250, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 100 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.json`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

## Controller

Today: `{"type": "joint_position", "normalized": false}` on the carried model's actuators. Original: 14-D joint positions (6 joints and a gripper an arm); `ee` pose control is the other action type.

## Covers

`load_actors` (block half-size 0.03 x 0.03 x 0.1, start x -0.25 to -0.05, y 0 to 0.25, yaw +-0.2 rad; pad half-size 0.05 x 0.05 x 0.005, x 0.1 to 0.25, y 0.15 to 0.2) and `check_success` (the block's functional point within 0.03 m in x and y and 0.01 m in z of the pad's, right gripper open).

## Leaves out

domain randomisation, which is the benchmark's point (clutter from 731 objects, table height, textures, light, language templates: forks and rows over this package); the five embodiment pairs; `play_once` (the scripted expert built on a motion planner); the 50-task list; wrist cameras.

## What this taught the package form

RoboTwin tests named functional points of an object, not its centre: `objects.json` should carry named points as sites (done here as `box_bottom`, `target_top`). A gripper-open test is a joint atom.

## Unverified

- pad z draw
- functional point indices 0 and 1 mean bottom and top
- finger joint name and the 0.03 m open threshold
- sim and control rates, horizon
