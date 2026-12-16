# Example: SimplerEnv `PutCarrotOnPlateInScene-v0` (WidowX, Bridge setup) as a Render Box environment package

Source read: `mani_skill2_real2sim/envs/custom_scenes/put_on_in_scene.py` (simpler-env/ManiSkill2_real2sim, MIT). Written, not run. Made by `examples/the generator (one table for eleven suites);
`hidden/verify.py` is the same generated file in each and reads only the package.

## Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie trossen_wx250s` (BSD-3-Clause) into `env/assets/robots/trossen_wx250s/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 500, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 24 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.json`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

## Controller

Today: `{"type": "joint_position", "normalized": true}` on the carried model's actuators. Original: arm `pd_ee_target_delta_pose_align2` and gripper `pd_joint_pos` (7-D end-effector delta) at 5 Hz, sim 500 Hz.

## Covers

the success rule `src_on_target` (plan position within the plate, at most 0.02 m above it, resting on it and released); 24 frozen layouts; 60 steps at 5 Hz; the instruction string.

## Leaves out

what the benchmark is for: the real-photo background, the tuned robot colours and controller gains that make simulated success track real success (needs `real2sim` assets and a matched camera); the Google Robot tasks; the partial-credit flags (`moved_correct_obj`, `consecutive_grasp`).

## What this taught the package form

A reset can be a frozen list with no distribution: `dist: choice` over rows, and one row sets two bodies.

## Unverified

- the 24 layouts and both object sizes
- robot mount pose and horizon 60
- Menagerie wx250s names
