---
name: dm-control-locomotion
title: dm_control locomotion (CMU humanoid, rodent, ant, soccer, mazes)
description: Composer tasks: a walker (CMU humanoid, rodent, ant, fruit fly) in a procedural arena (corridors with gaps and walls, mazes, bowl, floors with targets) doing run, go-to-target, maze foraging, escape, reach.
aliases: dm control locomotion, multi-agent humanoid soccer
systems: humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, reinforcement-learning-policy
licence: Apache-2.0 (code); Apache-2.0 models; CMU motion capture clips are free to use (mocap.cs.cmu.edu terms) (assets); CMU mocap, free (data)
---
# dm_control locomotion (CMU humanoid, rodent, ant, soccer, mazes)

## What it measures

Composer tasks: a walker (CMU humanoid, rodent, ant, fruit fly) in a procedural arena (corridors with gaps and walls, mazes, bowl, floors with targets) doing run, go-to-target, maze foraging, escape, reach. Apache-2.0.

- **Tasks:** unclear
- **Success check:** task classes return reward and should_terminate_episode (dm_control/locomotion/tasks/corridors.py, go_to_target.py, random_goal_maze.py, escape.py, reach.py)
- **Observations:** egocentric camera plus proprioception
- **Actions:** joint position or torque
- **Language instructions:** no
- **Demonstrations:** CMU mocap reference clips

## Environment

- **Engine:** MuJoCo (Composer, PyMJCF)
- **Scenes:** 7
- **Objects:** 0
- **Robots:** CMU humanoid, rodent, ant, fruit fly v2, jumping ball
- **Definition files:** walker (walkers/*.py) + arena (arenas/corridors.py, mazes.py, bowl.py, floors.py, covering.py) + task, composed in Python with PyMJCF; arenas are procedural
- **Assets come from:** procedural arenas, hand-made walkers

`dm_control/locomotion/walkers/*.py`, `arenas/*.py`, `tasks/*.py`, composed with PyMJCF; observations include an egocentric camera.

Hand-made walkers; arenas generated per episode.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** the walker's MJCF exported once from dm_control, or a Menagerie body.
2. **Arena.** a corridor or maze generator in the script writing boxes and height fields.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): the task's reward and termination.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes return scaled to [0, 1]; `render ale export`, `render ale lint`.

## Checks

Same seed gives the same corridor layout as Composer; random-policy returns match.

## Sources

- Code: https://github.com/google-deepmind/dm_control
- Paper: https://arxiv.org/abs/2006.12983
- Licence of code: Apache-2.0
- Licence of assets: Apache-2.0 models; CMU motion capture clips are free to use (mocap.cs.cmu.edu terms)
- Licence of data: CMU mocap, free
- Files read: `tree: dm_control/locomotion/{tasks,walkers,arenas}`; `dm_control/suite/__init__.py`

## Not available yet

- dm_control output (Task over MJCF, dm_env TimeStep) in a second interpreter; the image refuses dm-control beside MuJoCo (format exporter, S).
- Terrain generator to MJCF: height fields and box terrains (slopes, stairs, stepping stones, gaps, noise) on a difficulty grid (asset source, S).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- Batched camera rendering for vision policies (thousands of frames a second) (scale, L).

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
