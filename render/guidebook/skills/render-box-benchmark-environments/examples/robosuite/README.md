# Example: robosuite `Lift` as a Render Box environment package

Source read: `robosuite/environments/manipulation/lift.py` (ARISE-Initiative/robosuite, MIT). Written, not run. Made by `examples/the generator (one table for eleven suites);
`hidden/verify.py` is the same generated file in each and reads only the package.

## Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie franka_emika_panda` (Apache-2.0) into `env/assets/robots/franka_emika_panda/` with its meshes.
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

Today: `{"type": "joint_position", "normalized": true}` on the carried model's actuators. Original: OSC_POSE (7-D: delta position, delta axis-angle, gripper) at 20 Hz.

## Covers

table size and height; cube start box (x, y in +-0.03 m, any yaw, z offset 0.01); success when the cube centre is more than 0.04 m above the table top; control 20 Hz, horizon 1000.

## Leaves out

the cube size draw (0.020 to 0.022 m half-extent: a geom-size model edit, fixed at 0.021 here); the operational-space controller, so actions are joint targets and not action-compatible; the dense reward; robosuite's robot and gripper swap; camera pose of `agentview`.

## What this taught the package form

A size draw is a model edit on a geom; `reset.json` targets need `geom:<name>/size` next to body and site.

## Unverified

- mount height 0.8 (robosuite mounts add about 0.11 m)
- cube mass
- attach syntax and prefixed names
