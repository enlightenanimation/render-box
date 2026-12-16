# Example: Franka Kitchen, `microwave` sub-task as a Render Box environment package

Source read: `gymnasium_robotics/envs/franka_kitchen/kitchen_env.py`, `franka_env.py` (Farama-Foundation/Gymnasium-Robotics, MIT). Written, not run. Made by `examples/the generator (one table for eleven suites);
`hidden/verify.py` is the same generated file in each and reads only the package.

## Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie franka_emika_panda` (Apache-2.0) into `env/assets/robots/franka_emika_panda/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 500, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 1 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.json`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

## Controller

Today: `{"type": "joint_velocity", "max_velocity": 2.0}` on the carried model's actuators. Original: 9-D joint velocity in [-1, 1] (7 arm joints, 2 fingers), frame skip 40, with velocity limits.

## Covers

the sub-task's goal (joint 22 of qpos at -0.75 rad) and the 0.3 threshold; velocity control with frame skip 40 (12.5 Hz at a 2 ms step); horizon 280; a deterministic start.

## Leaves out

the other six sub-tasks and `tasks_to_complete` (a package a sub-task; the composite is an `and`, with `remove_task_when_completed` as order-free completion); the 59-D observation with noise 0.01; the kitchen meshes; the two-finger action (the carried Panda has one gripper actuator: 8 controls, not 9).

## What this taught the package form

A goal-conditioned suite's success is `joint within [lo, hi]`; the tolerance belongs in `objects.json` so the D4RL and Minari relabelling can read it. A non-integer control rate (12.5 Hz) must be allowed.

## Unverified

- max_velocity 2.0 rad/s
- hinge range and sign of opening
- timestep 0.002
