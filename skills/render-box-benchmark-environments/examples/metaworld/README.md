# Example: Meta-World `reach-v3` as a Render Box environment package

Source read: `metaworld/assets/sawyer_xyz/sawyer_reach_v3.xml`, `metaworld/envs/sawyer_reach_v3.py`,
`metaworld/sawyer_xyz_env.py`, `metaworld/__init__.py` (Farama-Foundation/Metaworld, MIT). Written, not run.

## Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
2. `physics.run {model: env/scene.xml, steps: 400, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene is stable and the picture shows hand, puck and goal.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `reset.json`,
   draws 50 rows with seed 0, applies the rejection, writes `hidden/episodes.json`; `world_change` stores it.
4. `physics.control` session: `reset`, then a few `steps` with `ctrl` to see `obs.json`. It cannot move the mocap
   body (`# gap: physics.control sets no mocap pose`), so the weld-driven action is only exercised in `sandbox.run`.
5. `sandbox.run`: the oracle (move the mocap straight to the goal, the form of the suite's scripted reach policy)
   writes `actions.npz`; then `hidden/verify.py` on an empty submission (0) and on the oracle's (1).
6. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

## Covers

The task's object, goal site, actuators and weld (copied values); the reset box for object and goal with the
0.15 m rejection; the 50 frozen goals; the action (delta xyz × 1/100, clipped to the mocap bounds, frame skip 5);
success at 0.05 m; horizon 500.

## Leaves out

The Sawyer arm itself (the original welds a mocap body to the real hand of a full arm model: bring
`xyz_base.xml` and its meshes, MIT, into `env/assets/` for the real kinematics and pictures); the dense reward
(`compute_reward`); the table and wall scenery of `basic_scene.xml`; the MT/ML benchmark classes (a suite is one
package a task under `world_group_open`).

## What this taught the package form

- `reset.json` needed `fixed` (the hand's start) and a rejection atom between two variables. Added.
- The goal is a **model edit** (`model.site("goal").pos`), not state: `episodes.json` rows need named columns
  (`obj`, `goal`), not only `qpos`/`qvel`.
- `observe.json` needed `stack` and `pad_to` for the 39-D layout.
- `robot.json` needed `mocap_weld` with clip bounds; `physics.control` needs a mocap input before a session can
  drive this suite.
