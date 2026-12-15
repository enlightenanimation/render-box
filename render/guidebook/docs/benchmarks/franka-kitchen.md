---
name: franka-kitchen
title: Franka Kitchen
description: One kitchen, a 9-DoF Franka, seven sub-tasks (microwave, kettle, two burners, light switch, slide cabinet, hinge cabinet); a staple of offline and goal-conditioned learning through D4RL and Minari (2019, Google; maintained in Gymnasium-Robo
aliases: multi-stage kitchen
systems: fixed-base-arm-and-gripper, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (Farama); original Apache-2.0 (code); in repo, Apache/MIT (hand-made kitchen XML) (assets); D4RL/Minari kitchen sets, Apache/CC BY (data)
---
# Franka Kitchen

## What it measures

One kitchen, a 9-DoF Franka, seven sub-tasks (microwave, kettle, two burners, light switch, slide cabinet, hinge cabinet); a staple of offline and goal-conditioned learning through D4RL and Minari (2019, Google; maintained in Gymnasium-Robotics, MIT). MuJoCo.

- **Tasks:** 7
- **Success check:** each named subtask done when joint/object qpos within 0.3 of goal (BONUS_THRESH) in kitchen_env.py
- **Observations:** 59-D state
- **Actions:** 9-D joint velocity
- **Language instructions:** no
- **Demonstrations:** D4RL kitchen-complete/partial/mixed

## Environment

- **Engine:** MuJoCo
- **Scenes:** 1 kitchen
- **Objects:** microwave, kettle, burners, light, 2 cabinets
- **Robots:** Franka Panda (9-DoF velocity)
- **Definition files:** gymnasium_robotics/envs/franka_kitchen/kitchen_env.py + franka_env.py + assets/kitchen_franka/*.xml; tasks_to_complete list picks goals
- **Assets come from:** hand-made

`gymnasium_robotics/envs/franka_kitchen/kitchen_env.py` (goal joint values per sub-task, `tasks_to_complete`, done when the object's joints are within 0.3 of the goal), `franka_env.py` (robot, velocity control, noise) and the MJCF tree in `gymnasium_robotics/envs/assets/kitchen_franka/` (21 files). The original is `adept_envs/adept_envs/franka/kitchen_multitask_v0.py` in `google-research/relay-policy-learning` (Apache-2.0).

Hand-made MJCF and meshes in the repository.

## Build it in Render Box

Verdict: **today**. today.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*. The environment is one MJCF plus a table of goal joint values.
1. `cad.build` each appliance with its hinge or slide joint; `mesh.collision`.
2. Assemble the kitchen MJCF, keeping the joint names the Python file reads, or write a sibling environment file with new names.
3. `physics.run` to sweep each joint through its range; `physics.measure`.
4. Verifier: joint distance to goal under 0.3, per sub-task, on the final state.
5. New kitchens (layouts, appliance sets) are forks.

### Worked example: Franka Kitchen, `microwave` sub-task as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie franka_emika_panda` (Apache-2.0) into `env/assets/robots/franka_emika_panda/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 500, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 1 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.npz`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

#### Controller

Today: `{"type": "joint_velocity", "max_velocity": 2.0}` on the carried model's actuators. Original: 9-D joint velocity in [-1, 1] (7 arm joints, 2 fingers), frame skip 40, with velocity limits.

#### Covers

the sub-task's goal (joint 22 of qpos at -0.75 rad) and the 0.3 threshold; velocity control with frame skip 40 (12.5 Hz at a 2 ms step); horizon 280; a deterministic start.

#### Leaves out

the other six sub-tasks and `tasks_to_complete` (a package a sub-task; the composite is an `and`, with `remove_task_when_completed` as order-free completion); the 59-D observation with noise 0.01; the kitchen meshes; the two-finger action (the carried Panda has one gripper actuator: 8 controls, not 9).

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/franka-kitchen/`.

## Checks

Replay 100 D4RL kitchen-complete trajectories from their stored states: every sub-task verdict equal; final joint values within 0.01.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (D4RL kitchen-complete/partial/mixed), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with Franka Kitchen installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/Farama-Foundation/Gymnasium-Robotics
- Paper: arxiv.org/abs/1910.11956
- Licence of code: MIT (Farama); original Apache-2.0
- Licence of assets: in repo, Apache/MIT (hand-made kitchen XML)
- Licence of data: D4RL/Minari kitchen sets, Apache/CC BY
- Files read: `gymnasium_robotics/envs/franka_kitchen/kitchen_env.py`; `adept_envs/adept_envs/franka/kitchen_multitask_v0.py`

## Not available yet

- Gymnasium-Robotics in a harness image to prove the swap loads.
- Offline datasets for a new kitchen need a data-collecting policy.

- Closed-loop rollouts at volume: `physics.control` is one call a step and one world a session; `physics.batch` holds `ctrl` constant.

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
