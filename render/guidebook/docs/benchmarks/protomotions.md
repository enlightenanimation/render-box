---
name: protomotions
title: ProtoMotions
description: NVIDIA's humanoid motion framework across five simulators, with terrain and large motion libraries.
aliases: 
systems: humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, reinforcement-learning-policy
licence: Apache-2.0 (code); SMPL body model is licence-gated; robot models per maker (assets); AMASS (licence-gated) (data)
---
# ProtoMotions

## What it measures

NVIDIA's humanoid motion framework across five simulators, with terrain and large motion libraries. Apache-2.0; needs SMPL and AMASS for its main results.

- **Tasks:** unclear
- **Success check:** tracking success rate (no body farther than a threshold from the reference) and mean per-joint error
- **Observations:** state, terrain height maps
- **Actions:** PD targets
- **Language instructions:** no
- **Demonstrations:** AMASS-scale motion libraries

## Environment

- **Engine:** Isaac Gym, Isaac Lab, Genesis, Newton, MuJoCo
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** SMPL and SMPL-X humanoids, G1, H1
- **Definition files:** config classes for robot, simulator, terrain, motion library
- **Assets come from:** procedural terrain

Configs for robot, simulator, terrain, motion library.

SMPL bodies (gated), AMASS (gated).

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** G1 or H1 from Menagerie; `human.build` for a film figure is not a simulation body.
2. **Arena.** terrain grid.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): tracking task.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes tracking success rate scaled to [0, 1]; `render ale export`, `render ale lint`.

## Checks

Tracking success on an open clip set at the 0.5 m threshold.

## Sources

- Code: https://github.com/NVlabs/ProtoMotions
- Licence of code: Apache-2.0
- Licence of assets: SMPL body model is licence-gated; robot models per maker
- Licence of data: AMASS (licence-gated)
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Open reference motions retargeted to robot bodies; AMASS, SMPL and LAFAN1 are gated or non-commercial (asset source, M).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Terrain generator to MJCF: height fields and box terrains (slopes, stairs, stepping stones, gaps, noise) on a difficulty grid (asset source, S).

What it needs, in one line: Open reference motions retargeted to robot bodies; AMASS, SMPL and LAFAN1 are gated or non-commercial; Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
24. Reference-motion set and retargeting for tracking tasks (open motion capture retargeted to the robot set), with a ... (asset set, effort M)
