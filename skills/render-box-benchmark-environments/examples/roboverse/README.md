# Example: RoboVerse `stack_cube` (MetaSim task; also the native bundle form) as a Render Box environment package

Source read: `roboverse_pack/tasks/maniskill/stack_cube.py`, `packages/metasim/AGENTS.md` (RoboVerseOrg/RoboVerse, Apache-2.0). Written, not run. Made by `examples/the generator (one table for eleven suites);
`hidden/verify.py` is the same generated file in each and reads only the package.

## Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie franka_emika_panda` (Apache-2.0) into `env/assets/robots/franka_emika_panda/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 500, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 100 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.json`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

## Controller

Today: `{"type": "joint_position", "normalized": false}` on the carried model's actuators. Original: joint position targets by joint name (MetaSim's action is a dict of `dof_pos_target`).

## Covers

the scenario (two cubes, sizes, masses, robot) and the checker: `RelativeBboxDetector` with relative position (0, 0, 0.04), bounds +-0.02 m, base orientation ignored; 250 steps.

## Leaves out

the start states, which the original reads from `roboverse_data/trajs/maniskill/stack_cube/v2/franka_v2.pkl.gz` (drawn here as ManiSkill draws them); the other backends (the same task on Isaac, SAPIEN, Genesis, Newton); the dense-reward variant; the release test (ManiSkill's own StackCube also asks that the cube is not grasped and is static).

## What this taught the package form

The package is already RoboVerse's native bundle under other names: `scene.xml` is `model.xml`, `episodes.json` is `init.npz`, and `success.json` is `goal.json` once atoms are written as `[["On", ["cube", "base"]]]`. An exporter is a rename and one small translation.

## Unverified

- the start region and the rejection distance
- control rate 50 Hz
- attach syntax and prefixed names
