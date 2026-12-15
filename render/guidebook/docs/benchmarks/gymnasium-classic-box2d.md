---
name: gymnasium-classic-box2d
title: Gymnasium classic control and Box2D (CartPole, Pendulum, BipedalWalker, LunarLander, CarRacing)
description: CartPole, Pendulum, Acrobot, MountainCar; BipedalWalker, LunarLander, CarRacing.
aliases: gymnasium classic box2d
systems: 
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, reinforcement-learning-policy
licence: MIT (code); MIT (drawn by code) (assets); none (data)
---
# Gymnasium classic control and Box2D (CartPole, Pendulum, BipedalWalker, LunarLander, CarRacing)

## What it measures

CartPole, Pendulum, Acrobot, MountainCar; BipedalWalker, LunarLander, CarRacing. MIT.

- **Tasks:** 10
- **Success check:** return thresholds in the registration (reward_threshold) and termination rules in each env file
- **Observations:** state vector; CarRacing pixels
- **Actions:** discrete or continuous
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** own equations; Box2D
- **Scenes:** 10
- **Objects:** 0
- **Robots:** cart-pole, pendulum, acrobot, mountain car, 2D biped, lander, top-down car
- **Definition files:** one Python file an environment, physics written inline or through Box2D
- **Assets come from:** procedural

One Python file each with the dynamics inline (classic) or through Box2D.

Drawn by code.

## Build it in Render Box

Verdict: **today**. `today`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. Classic control ships in Gymnasium core, which the image carries: runs in `sandbox.run` today.
2. New variants are a short Python class; a MuJoCo version of each is a ten-line MJCF `physics.run` steps.
3. Box2D is not known to be in the image: rebuild BipedalWalker and LunarLander with Rapier 2D (carried) or MuJoCo.

## Checks

CartPole-v1 and Pendulum-v1 returns of a fixed linear controller match Gymnasium's exactly.

## Sources

- Code: https://github.com/Farama-Foundation/Gymnasium
- Paper: https://arxiv.org/abs/2407.17032
- Licence of code: MIT
- Licence of assets: MIT (drawn by code)
- Licence of data: none
- Files read: `README (first 5,000 characters)`; `tree: gymnasium/envs/`

## Not available yet

- Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world (format exporter, M).

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
