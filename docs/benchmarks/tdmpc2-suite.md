---
name: tdmpc2-suite
title: TD-MPC2 multi-task suite (MT30, MT80)
description: 104 tasks across DMControl (39, 11 custom), Meta-World (50), ManiSkill2 (5) and MyoSuite (10), with a 545M-transition dataset.
aliases: tdmpc2 suite
systems: human-body-and-biomechanics
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, reinforcement-learning-policy
licence: MIT (code); those of the suites it wraps (assets); 545M-transition offline dataset (MT80) (data)
---
# TD-MPC2 multi-task suite (MT30, MT80)

## What it measures

104 tasks across DMControl (39, 11 custom), Meta-World (50), ManiSkill2 (5) and MyoSuite (10), with a 545M-transition dataset. MIT.

- **Tasks:** 104
- **Success check:** each wrapped suite's own return or success
- **Observations:** state or pixels
- **Actions:** continuous
- **Language instructions:** no
- **Demonstrations:** offline replay data on Hugging Face

## Environment

- **Engine:** MuJoCo (dm_control, Meta-World, MyoSuite), SAPIEN (ManiSkill2)
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** DMC robots, Sawyer, MyoHand
- **Definition files:** envs/ wrappers; 39 DMControl tasks (11 custom), 50 Meta-World, 5 ManiSkill2, 10 MyoSuite (README)
- **Assets come from:** as wrapped suites

Wrappers in `envs/`; custom DMC tasks are extra task functions on existing domains.

As the wrapped suites.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. Each member is produced as its own suite's anatomy says.
2. A new custom task is a reward function on an existing model: a few lines in the environment class.

## Checks

Per-suite proofs apply.

## Sources

- Code: https://github.com/nicklashansen/tdmpc2
- Paper: https://arxiv.org/abs/2310.16828
- Licence of code: MIT
- Licence of assets: those of the suites it wraps
- Licence of data: 545M-transition offline dataset (MT80)
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- dm_control output (Task over MJCF, dm_env TimeStep) in a second interpreter; the image refuses dm-control beside MuJoCo (format exporter, S).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Offline dataset writer: Minari or HDF5 episodes with the environment spec, from rollouts (format exporter, S).

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
