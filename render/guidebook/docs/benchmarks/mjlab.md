---
name: mjlab
title: mjlab
description: Isaac Lab's manager-based API on MuJoCo Warp: velocity tracking, motion tracking (G1), cube lifting (YAM), cart-pole.
aliases: 
systems: humanoid, quadruped-and-legged-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, reinforcement-learning-policy
licence: Apache-2.0 (lab_api utilities BSD-3-Clause from Isaac Lab) (code); per-robot (assets); motion files from a registry (data)
---
# mjlab

## What it measures

Isaac Lab's manager-based API on MuJoCo Warp: velocity tracking, motion tracking (G1), cube lifting (YAM), cart-pole. Apache-2.0; 3,540 stars in about a year.

- **Tasks:** unclear
- **Success check:** termination and reward managers (src/mjlab/tasks/<task>/mdp/rewards.py, terminations.py); tracking has mdp/metrics.py and scripts/evaluate.py
- **Observations:** manager-based observation groups
- **Actions:** joint position targets
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** MuJoCo Warp
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** G1, Go1, YAM, cart-pole
- **Definition files:** Isaac Lab style: an env cfg dataclass naming scene, observations, actions, commands, rewards, terminations, events; terrain generator with box and height-field sub-terrains (stairs, stepping stones, Perlin noise, pyramid slope, wave)
- **Assets come from:** procedural terrains; Menagerie-style MJCF

`src/mjlab/tasks/<task>/<task>_env_cfg.py`: a config naming scene entities (MJCF), observation groups, actions, commands, `mdp/rewards.py`, `mdp/terminations.py`, events (pushes, randomization) and a terrain generator with box sub-terrains (pyramid stairs, stepping stones, narrow beams, random grid) and height-field ones (Perlin noise, pyramid slope, wave, discrete obstacles).

Menagerie-style MJCF; motions fetched from a registry.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files (configs are Python over MJCF)*.

1. **Robot.** Menagerie MJCF as inputs.
2. **Arena.** the terrain a NumPy script writes; mjlab's own generator is the reference for shapes and difficulty.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): reward, termination and command terms as functions with weights.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes tracking error and fall rate scaled to [0, 1]; `render ale export`, `render ale lint`.

## Checks

mjlab loads our MJCF entity and our terrain; a policy trained in mjlab runs in our CPU environment with matching returns.

## Sources

- Code: https://github.com/mujocolab/mjlab
- Paper: none found
- Licence of code: Apache-2.0 (lab_api utilities BSD-3-Clause from Isaac Lab)
- Licence of assets: per-robot
- Licence of data: motion files from a registry
- Files read: `README.md`; `tree: src/mjlab/tasks/ and terrain docs`

The shortest path to Isaac Lab's task set without Isaac Sim.

## Not available yet

- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie) (asset source, S).
- Terrain generator to MJCF: height fields and box terrains (slopes, stairs, stepping stones, gaps, noise) on a difficulty grid (asset source, S).
- Per-row model randomization and timed pushes: mass, friction, gains, delays, external forces (rows vary state only) (engine, M).

What it needs, in one line: Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl); GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
