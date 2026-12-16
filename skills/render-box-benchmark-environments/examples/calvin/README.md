# Example: CALVIN `open_drawer` (environment D) as a Render Box environment package

Source read: `calvin_models/conf/callbacks/rollout/tasks/new_playtable_tasks.yaml` (mees/calvin, MIT), `calvin_env/envs/tasks.py` (mees/calvin_env, MIT). Written, not run. Made by `examples/the generator (one table for eleven suites);
`hidden/verify.py` is the same generated file in each and reads only the package.

## Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie franka_emika_panda` (Apache-2.0) into `env/assets/robots/franka_emika_panda/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 240, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 1 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.json`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

## Controller

Today: `{"type": "joint_position", "normalized": true}` on the carried model's actuators. Original: 7-D end-effector action (absolute or relative pose, gripper) at 30 Hz on PyBullet (240 Hz).

## Covers

the task table's line `open_drawer: [move_door_rel, 'base__drawer', 0.12]`: the drawer joint must move 0.12 m from where the segment began; 360 steps a sub-task at 30 Hz; three phrasings of the instruction.

## Leaves out

the headline protocol (1,000 chains of five instructions, each starting where the last ended: five packages run in one session, scored 0 to 5); the start states, which come from the play data; the other 33 tasks; the door, switch, button and light; PyBullet's contact model; the tactile and depth channels.

## What this taught the package form

CALVIN's checks compare the end of a segment with its start: the predicate needed `start_relative` on the joint atom. A chain of tasks is a list of packages over one world, which `eval.json` cannot say yet.

## Unverified

- all geometry
- the instruction phrasings beyond the first
- attach syntax and prefixed names
