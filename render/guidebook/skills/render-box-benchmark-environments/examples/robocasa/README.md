# Example: RoboCasa `PickPlaceCounterToCabinet` as a Render Box environment package

Source read: `robocasa/environments/kitchen/atomic/kitchen_pick_place.py`, `robocasa/utils/object_utils.py` (robocasa/robocasa, MIT). Written, not run. Made by `examples/the generator (one table for eleven suites);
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

Today: `{"type": "joint_position", "normalized": true}` on the carried model's actuators. Original: PandaOmron: OSC arm (6), gripper (1), base (3), torso (1) and a mode switch, 12-D at 20 Hz.

## Covers

`_check_success`: the object inside the cabinet and the gripper more than 0.25 m from it; the object's start region on the counter with a distractor; the instruction's form; 20 Hz.

## Leaves out

the kitchen (10 layouts by 10 styles, drawn from YAML), the object set (Objaverse and generated meshes with mixed terms), the cabinet door (opened at reset in the original), the mobile base and torso, the second distractor inside the cabinet, the three camera views, the 100-demonstration sets.

## What this taught the package form

`in(a, region)` needs the region as a box site with its own frame; the hand-far test is `not distance`. The object is a draw over a category, which is a row that changes a file: a fork, not a column.

## Unverified

- gripper reference: the original measures from the end-effector site, here from body `r_hand`
- horizon 500
- all sizes
