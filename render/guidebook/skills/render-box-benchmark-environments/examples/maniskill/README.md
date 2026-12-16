# Example: ManiSkill `PickCube-v1` as a Render Box environment package

Source read: `mani_skill/envs/tasks/tabletop/pick_cube.py`, `pick_cube_cfgs.py` (haosulab/ManiSkill, Apache-2.0). Written, not run. Made by `examples/the generator (one table for eleven suites);
`hidden/verify.py` is the same generated file in each and reads only the package.

## Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie franka_emika_panda` (Apache-2.0) into `env/assets/robots/franka_emika_panda/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 100, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 100 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.json`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

## Controller

Today: `{"type": "joint_position", "normalized": true}` on the carried model's actuators. Original: `pd_joint_delta_pos` by default; `pd_joint_pos` and `pd_ee_delta_pose` are other control modes; control 20 Hz, sim 100 Hz.

## Covers

cube half-size 0.02; cube start in +-0.1 m with any yaw; goal in +-0.1 m, up to 0.3 m above the cube; success when the cube is within 0.025 m of the goal and every arm joint moves slower than 0.2 rad/s; 50 steps at 20 Hz.

## Leaves out

GPU-parallel worlds (one world a row here; MuJoCo Warp later); the default delta-joint control mode (targets are absolute here); the dense reward; the other 13 supported robots; `is_grasped` in `evaluate`.

## What this taught the package form

`static(robot)` needs its joint list and a speed limit; an episode of 50 steps makes `end_on_success` false the right default for ManiSkill (success is read at the last step).

## Unverified

- table extent and base camera pose
- initial arm pose noise (0.02 rad in the original)
- attach syntax and prefixed names
