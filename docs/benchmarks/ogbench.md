---
name: ogbench
title: OGBench
description: Offline goal-conditioned RL: 85 datasets and 410 tasks on point, ant and humanoid mazes, ant soccer, and a UR5e with cubes, scenes and puzzles.
aliases: offline goal-conditioned RL
systems: humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, reinforcement-learning-policy
licence: MIT (code); MIT in repository (not read file by file) (assets); 85 datasets (README) (data)
---
# OGBench

## What it measures

Offline goal-conditioned RL: 85 datasets and 410 tasks on point, ant and humanoid mazes, ant soccer, and a UR5e with cubes, scenes and puzzles. MIT.

- **Tasks:** 410
- **Success check:** goal reached within a threshold, five evaluation goals a task
- **Observations:** state or pixels
- **Actions:** continuous
- **Language instructions:** no
- **Demonstrations:** 85 datasets

## Environment

- **Engine:** MuJoCo
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** point, ant, humanoid, ant soccer, UR5e arm with cubes, scenes, puzzles
- **Definition files:** Gymnasium envs over MJCF mazes and manipulation scenes; datasets as NPZ
- **Assets come from:** procedural mazes, hand-made scenes

Gymnasium environments over MJCF mazes (grids) and scenes; five evaluation goals a task; datasets as NPZ.

Procedural mazes, hand-made scenes.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*.

1. **Robot.** ant and humanoid are the Gymnasium XML; UR5e from Menagerie.
2. **Arena.** maze from a grid; cubes and buttons as primitives.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): goal sampling and the reached test.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes the success rate over five goals scaled to [0, 1]; `render ale export`, `render ale lint`.

## Checks

Maze layouts identical by grid; goal-reaching rate of the suite's scripted data collector matches.

## Sources

- Code: https://github.com/seohongpark/ogbench
- Paper: https://arxiv.org/abs/2410.20092
- Licence of code: MIT
- Licence of assets: MIT in repository (not read file by file)
- Licence of data: 85 datasets (README)
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Offline dataset writer: Minari or HDF5 episodes with the environment spec, from rollouts (format exporter, S).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie) (asset source, S).
- Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world (format exporter, M).

What it needs, in one line: Offline dataset writer: Minari or HDF5 episodes with the environment spec, from rollouts; Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
