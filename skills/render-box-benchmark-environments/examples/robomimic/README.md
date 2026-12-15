# Example: robomimic `Square` (robosuite `NutAssemblySquare`) as a Render Box environment package

Source read: `robosuite/environments/manipulation/nut_assembly.py`; robomimic dataset layout from its README (ARISE-Initiative/robomimic, MIT). Written, not run. Made by `examples/the generator (one table for eleven suites);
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

Today: `{"type": "joint_position", "normalized": true}` on the carried model's actuators. Original: OSC_POSE (7-D) at 20 Hz; robomimic evaluates with horizon 400.

## Covers

table height 0.82; the nut's start box (x -0.115 to -0.11, y 0.11 to 0.225, any yaw, z offset 0.02); success when the nut is within 0.03 m of peg1 in x and in y and below table + 0.05 m; horizon 400.

## Leaves out

the 200 proficient-human demonstrations and the HDF5 they come in (`env/demos/demos.hdf5`: `data/demo_i/{states, actions, obs/*}`, `model_file` attribute, `mask/{train,valid}`; written by (not available yet)); the wrist camera (it lives in the carried robot model); OSC actions; the round nut.

## What this taught the package form

The predicate needed a one-axis offset atom: robosuite tests x and y apart, not a distance.

## Unverified

- peg positions (0.23, +-0.10, 0.85) and sizes
- nut geometry and mass
- attach syntax and prefixed names
