---
name: aerial-gym
title: Aerial Gym Simulator
description: GPU-parallel multirotor navigation with depth and lidar in procedural obstacle rooms.
aliases: GPU multirotor, aerial gym
systems: drone-and-aerial-vehicle
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: BSD-3-Clause (code); own URDFs (assets); none (data)
---
# Aerial Gym Simulator

## What it measures

GPU-parallel multirotor navigation with depth and lidar in procedural obstacle rooms. BSD-3-Clause on Isaac Gym.

- **Tasks:** unclear
- **Success check:** position set-point and navigation rewards with collision termination
- **Observations:** state, depth, lidar
- **Actions:** several controller levels
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Isaac Gym with Warp rendering
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** quadrotors, fully actuated and morphing multirotors
- **Definition files:** Python configs for robot, controller, environment and task registries
- **Assets come from:** procedural obstacle rooms

Registries of robot, controller, environment and task configs.

Procedural rooms.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** Menagerie quadrotor.
2. **Arena.** room with seeded obstacles.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): set-point and navigation rewards, collision termination.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes the success rate scaled to [0, 1]; `render ale export`, `render ale lint`.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/aerial-gym/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Navigation success by obstacle count.

## Sources

- Code: https://github.com/ntnu-arl/aerial_gym_simulator
- Paper: https://arxiv.org/abs/2503.01471
- Licence of code: BSD-3-Clause
- Licence of assets: own URDFs
- Licence of data: none
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Drone aerodynamics as per-step forces (thrust map, drag, ground effect, downwash); physics.control cannot apply forces (engine, S).
- Batched camera rendering for vision policies (thousands of frames a second) (scale, L).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).

What it needs, in one line: Drone aerodynamics as per-step forces (thrust map, drag, ground effect, downwash); physics.control cannot apply forces; Batched camera rendering for vision policies (thousands of frames a second)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
