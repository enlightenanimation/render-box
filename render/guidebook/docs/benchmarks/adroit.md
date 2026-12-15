---
name: adroit
title: Adroit (hand manipulation suite)
description: Four dexterous tasks with a 24-DoF Shadow-style hand on an arm: open a door, hammer a nail, reorient a pen, relocate a ball (Rajeswaran et al., 2017; in Gymnasium-Robotics, MIT; D4RL and Minari datasets).
aliases: adroit, dexterous hand
systems: fixed-base-arm-and-gripper, dexterous-hand
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); in repo (Adroit hand model, Apache) (assets); D4RL human/cloned/expert (data)
---
# Adroit (hand manipulation suite)

## What it measures

Four dexterous tasks with a 24-DoF Shadow-style hand on an arm: open a door, hammer a nail, reorient a pen, relocate a ball (Rajeswaran et al., 2017; in Gymnasium-Robotics, MIT; D4RL and Minari datasets). MuJoCo.

- **Tasks:** 4
- **Success check:** goal_achieved flag per env (door hinge > 1.35, nail depth, pen orientation, ball near target)
- **Observations:** state
- **Actions:** 28-30-D joint
- **Language instructions:** no
- **Demonstrations:** 25 human demos per task (DAPG), D4RL sets

## Environment

- **Engine:** MuJoCo
- **Scenes:** 1 each
- **Objects:** door, hammer+nail, pen, ball
- **Robots:** Adroit 24-DoF Shadow hand on arm
- **Definition files:** gymnasium_robotics/envs/adroit_hand/adroit_{door,hammer,pen,relocate}.py + assets/adroit_hand/*.xml
- **Assets come from:** hand-made

`gymnasium_robotics/envs/adroit_hand/adroit_{door,hammer,pen,relocate}.py`, each loading one MJCF from `envs/assets/adroit_hand/` and reporting `success` from a state threshold (door hinge angle, nail depth, pen orientation error, ball-to-target distance). Resets sample the door, nail, pen target or ball position.

Hand-made; the Adroit hand model is open.

## Build it in Render Box

Verdict: **today**. today.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*.
1. Object with `cad.build` (door with latch and hinge, a tool, a peg), `mesh.collision`.
2. MJCF with the Adroit or Menagerie Shadow hand; `physics.run` checks the hand can reach and the mechanism moves.
3. Verifier: the threshold on the final state. Variants: forks with other object sizes, masses and targets.
4. `physics.batch` for reinforcement learning at scale.

### Worked example: Adroit `AdroitHandDoor-v1` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. Carry the robot: `Farama-Foundation/Gymnasium-Robotics envs/assets/adroit_hand` (Apache-2.0 (Adroit), MIT (Gymnasium-Robotics)) into `env/assets/robots/adroit/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 500, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 100 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.npz`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

#### Controller

Today: `{"type": "joint_position", "normalized": true}` on the carried model's actuators. Original: 28-D in [-1, 1], mapped to each actuator's range (`act_mean + a * act_rng`), frame skip 5.

#### Covers

the door position draw (x -0.3 to -0.2, y 0.25 to 0.35, z 0.252 to 0.35, a model edit of the frame body); zero joint start; success at hinge angle 1.35 rad; normalised 28-D joint targets; frame skip 5; 200 steps; the 39-D observation's parts.

#### Leaves out

the hand model's own file (carry it with its meshes and tendons); the dense reward and its sparse variant; the D4RL and Minari datasets (human, expert, cloned); the other three Adroit tasks.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/adroit/`.

## Checks

Replay the 25 human demonstrations a task from stored states: goal_achieved equal on all; then the D4RL expert policy on 100 episodes within 3 points.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (25 human demos per task (DAPG), D4RL sets), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with Adroit (hand manipulation suite) installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/Farama-Foundation/Gymnasium-Robotics
- Paper: arxiv.org/abs/1709.10087
- Licence of code: MIT
- Licence of assets: in repo (Adroit hand model, Apache)
- Licence of data: D4RL human/cloned/expert
- Files read: `gymnasium_robotics/envs/adroit_hand/adroit_door.py`; `gymnasium_robotics/envs/adroit_hand/adroit_relocate.py`

## Not available yet

- Human demonstrations (the 25 per task came from a glove); a retargeting path from `video.mocap` hand motion would supply them.

- Closed-loop rollouts at volume: `physics.control` is one call a step and one world a session; `physics.batch` holds `ctrl` constant.

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
