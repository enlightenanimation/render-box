---
name: humanoid-gym
title: Humanoid-Gym
description: legged_gym for humanoids with a MuJoCo sim-to-sim check; RobotEra XBot-L.
aliases: humanoid gym
systems: humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, reinforcement-learning-policy
licence: no licence file found by the API (README not checked for one) (code); XBot-L model in repository (assets); none (data)
---
# Humanoid-Gym

## What it measures

legged_gym for humanoids with a MuJoCo sim-to-sim check; RobotEra XBot-L. No licence file found by the API.

- **Tasks:** 1
- **Success check:** reward terms; sim-to-sim replay in MuJoCo as the transfer check
- **Observations:** proprioception with history
- **Actions:** joint position targets
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Isaac Gym, MuJoCo for sim-to-sim
- **Scenes:** 2
- **Objects:** 0
- **Robots:** RobotEra XBot-L
- **Definition files:** legged_gym fork with a humanoid config
- **Assets come from:** vendor

legged_gym layout with gait-phase rewards.

Vendor model.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** an open humanoid from Menagerie (G1, H1, T1, Berkeley Humanoid) in place of XBot-L.
2. **Arena.** plane or rough field.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): as legged_gym, with a gait clock.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes tracking error and fall rate scaled to [0, 1]; `render ale export`, `render ale lint`.

## Checks

Sim-to-sim: the same policy walks in both simulators.

## Sources

- Code: https://github.com/roboterax/humanoid-gym
- Paper: https://arxiv.org/abs/2404.05695
- Licence of code: no licence file found by the API (README not checked for one)
- Licence of assets: XBot-L model in repository
- Licence of data: none
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie) (asset source, S).
- Per-row model randomization and timed pushes: mass, friction, gains, delays, external forces (rows vary state only) (engine, M).

What it needs, in one line: Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl); GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
