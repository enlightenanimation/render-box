---
name: humanoid-tracking-sim2real
title: ASAP, HumanoidVerse and BeyondMimic (humanoid whole-body tracking for sim-to-real)
description: Whole-body tracking for a real Unitree G1: train in Isaac, check in MuJoCo, fit the gap to hardware.
aliases: humanoid tracking sim2real
systems: humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, reinforcement-learning-policy
licence: MIT (code); Unitree G1 model (assets); retargeted clips (LAFAN1 for G1 by Unitree, terms not read) (data)
---
# ASAP, HumanoidVerse and BeyondMimic (humanoid whole-body tracking for sim-to-real)

## What it measures

Whole-body tracking for a real Unitree G1: train in Isaac, check in MuJoCo, fit the gap to hardware. MIT.

- **Tasks:** unclear
- **Success check:** tracking error in simulation, then sim-to-sim in MuJoCo and on hardware
- **Observations:** proprioception with history
- **Actions:** joint position targets
- **Language instructions:** no
- **Demonstrations:** retargeted motion files

## Environment

- **Engine:** Isaac Gym, Isaac Lab, Genesis, MuJoCo
- **Scenes:** 1
- **Objects:** 0
- **Robots:** Unitree G1, H1
- **Definition files:** Hydra configs for robot, simulator, rewards, terminations, domain randomization, motion file
- **Assets come from:** vendor

Hydra configs for robot, simulator, rewards, terminations, randomization and a motion file; the task now ships in mjlab and Playground.

Unitree G1; retargeted clips.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** Menagerie `unitree_g1`.
2. **Arena.** a plane.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): tracking task with anchor-relative body errors.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes tracking rms scaled to [0, 1]; `render ale export`, `render ale lint`.

## Checks

A released tracking policy replays in our MuJoCo scene with the same error as in its own sim-to-sim step.

## Sources

- Code: https://github.com/LeCAR-Lab/ASAP
- Paper: https://arxiv.org/abs/2502.01143
- Licence of code: MIT
- Licence of assets: Unitree G1 model
- Licence of data: retargeted clips (LAFAN1 for G1 by Unitree, terms not read)
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

`physics.fit` already does the parameter-fitting half of ASAP's idea for up to 16 parameters.

## Not available yet

- Open reference motions retargeted to robot bodies; AMASS, SMPL and LAFAN1 are gated or non-commercial (asset source, M).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Per-row model randomization and timed pushes: mass, friction, gains, delays, external forces (rows vary state only) (engine, M).

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
24. Reference-motion set and retargeting for tracking tasks (open motion capture retargeted to the robot set), with a ... (asset set, effort M)
