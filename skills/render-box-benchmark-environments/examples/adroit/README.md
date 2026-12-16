# Example: Adroit `AdroitHandDoor-v1` as a Render Box environment package

Source read: `gymnasium_robotics/envs/adroit_hand/adroit_door.py` (Farama-Foundation/Gymnasium-Robotics, MIT). Written, not run. Made by `examples/the generator (one table for eleven suites);
`hidden/verify.py` is the same generated file in each and reads only the package.

## Calls, in order (operations that exist today)

1. Carry the robot: `Farama-Foundation/Gymnasium-Robotics envs/assets/adroit_hand` (Apache-2.0 (Adroit), MIT (Gymnasium-Robotics)) into `env/assets/robots/adroit/` with its meshes.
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

Today: `{"type": "joint_position", "normalized": true}` on the carried model's actuators. Original: 28-D in [-1, 1], mapped to each actuator's range (`act_mean + a * act_rng`), frame skip 5.

## Covers

the door position draw (x -0.3 to -0.2, y 0.25 to 0.35, z 0.252 to 0.35, a model edit of the frame body); zero joint start; success at hinge angle 1.35 rad; normalised 28-D joint targets; frame skip 5; 200 steps; the 39-D observation's parts.

## Leaves out

the hand model's own file (carry it with its meshes and tendons); the dense reward and its sparse variant; the D4RL and Minari datasets (human, expert, cloned); the other three Adroit tasks.

## What this taught the package form

The reset variable is a fixed body: `put` writes model.body_pos, so the row is a model edit and the verifier must rebuild the model for each row.

## Unverified

- timestep 0.002 (control 100 Hz)
- door and latch geometry
- hand file path, root body `forearm`, site `S_grasp`
