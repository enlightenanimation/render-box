---
name: unitree-rl
title: Unitree RL Gym and Unitree RL Lab
description: The vendor's baselines for Go2, H1, H1-2 and G1: legged_gym configs (BSD-3-Clause, 3,705 stars) and Isaac Lab configs (Apache-2.0, 1,498), with a MuJoCo replay step before hardware.
aliases: humanoid tracking sim-to-real stacks, unitree rl
systems: humanoid, quadruped-and-legged-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, reinforcement-learning-policy
licence: BSD-3-Clause (rl_gym); Apache-2.0 (rl_lab) (code); Unitree robot descriptions, BSD-3-Clause in unitree_ros and Menagerie (assets); none (data)
---
# Unitree RL Gym and Unitree RL Lab

## What it measures

The vendor's baselines for Go2, H1, H1-2 and G1: legged_gym configs (BSD-3-Clause, 3,705 stars) and Isaac Lab configs (Apache-2.0, 1,498), with a MuJoCo replay step before hardware.

- **Tasks:** unclear
- **Success check:** reward terms as legged_gym; deployment check is a MuJoCo replay of the trained policy
- **Observations:** proprioception and commands
- **Actions:** joint position targets
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Isaac Gym, with MuJoCo for sim-to-sim; RL Lab on Isaac Lab
- **Scenes:** 1
- **Objects:** 0
- **Robots:** Go2, H1, H1-2, G1
- **Definition files:** legged_gym layout: a config and env class per robot
- **Assets come from:** vendor

As legged_gym: one config and class a robot.

Unitree's own robot descriptions.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** Menagerie `unitree_go2`, `unitree_h1`, `unitree_g1`.
2. **Arena.** plane or terrain grid.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): as legged_gym.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes tracking error and fall rate scaled to [0, 1]; `render ale export`, `render ale lint`.

## Checks

Unitree's released policy file walks in our scene as in `unitree_mujoco`.

## Sources

- Code: https://github.com/unitreerobotics/unitree_rl_gym
- Licence of code: BSD-3-Clause (rl_gym); Apache-2.0 (rl_lab)
- Licence of assets: Unitree robot descriptions, BSD-3-Clause in unitree_ros and Menagerie
- Licence of data: none
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie) (asset source, S).
- Terrain generator to MJCF: height fields and box terrains (slopes, stairs, stepping stones, gaps, noise) on a difficulty grid (asset source, S).
- Per-row model randomization and timed pushes: mass, friction, gains, delays, external forces (rows vary state only) (engine, M).

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
