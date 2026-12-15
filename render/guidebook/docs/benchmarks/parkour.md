---
name: parkour
title: Extreme Parkour and Robot Parkour Learning
description: Quadruped parkour from a depth camera: gaps, hurdles, ramps, high steps.
aliases: parkour
systems: quadruped-and-legged-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, reinforcement-learning-policy
licence: CC BY-NC 4.0 (extreme-parkour); MIT (ZiwenZhuang/parkour, 1,156 stars) (code); vendor URDF (assets); none (data)
---
# Extreme Parkour and Robot Parkour Learning

## What it measures

Quadruped parkour from a depth camera: gaps, hurdles, ramps, high steps. Extreme Parkour is CC BY-NC (learn the recipe, do not ship the code); Robot Parkour Learning is MIT.

- **Tasks:** unclear
- **Success check:** reward terms; evaluation by how far along a course of gaps, hurdles and ramps the robot gets
- **Observations:** depth camera plus proprioception
- **Actions:** joint position targets
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Isaac Gym
- **Scenes:** unclear
- **Objects:** 0
- **Robots:** Unitree A1, Go1, Go2
- **Definition files:** legged_gym fork; parkour terrains built as height fields with goal waypoints
- **Assets come from:** procedural terrain

legged_gym forks; courses are height fields with goal waypoints; a teacher with terrain scans, a student with depth.

Procedural courses.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** Menagerie A1, Go1 or Go2.
2. **Arena.** a course generator: obstacle type, size and spacing by difficulty, with waypoints.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): waypoint-heading reward, depth observation from the model's camera.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes distance along the course scaled to [0, 1]; `render ale export`, `render ale lint`.

## Checks

Fraction of courses completed at each difficulty by a published policy matches within 10 points.

## Sources

- Code: https://github.com/chengxuxin/extreme-parkour
- Paper: https://arxiv.org/abs/2309.14341
- Licence of code: CC BY-NC 4.0 (extreme-parkour); MIT (ZiwenZhuang/parkour, 1,156 stars)
- Licence of assets: vendor URDF
- Licence of data: none
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Terrain generator to MJCF: height fields and box terrains (slopes, stairs, stepping stones, gaps, noise) on a difficulty grid (asset source, S).
- Batched camera rendering for vision policies (thousands of frames a second) (scale, L).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Per-row model randomization and timed pushes: mass, friction, gains, delays, external forces (rows vary state only) (engine, M).

What it needs, in one line: Terrain generator to MJCF: height fields and box terrains (slopes, stairs, stepping stones, gaps, noise) on a difficulty grid; Batched camera rendering for vision policies (thousands of frames a second)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
