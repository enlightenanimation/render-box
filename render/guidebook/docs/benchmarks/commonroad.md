---
name: commonroad
title: CommonRoad
description: Composable motion-planning benchmarks for road vehicles (TU Munich, since 2017): thousands of scenarios, each with a cost function and vehicle model id, and a public leaderboard of solutions.
aliases: motion planning benchmark
systems: road-vehicle-and-driving
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: BSD-3-Clause (code); hand-made + recorded (NGSIM, highD derived) (assets); BSD / per-scenario (data)
---
# CommonRoad

## What it measures

Composable motion-planning benchmarks for road vehicles (TU Munich, since 2017): thousands of scenarios, each with a cost function and vehicle model id, and a public leaderboard of solutions.

- **Success check:** cost functions + feasibility/collision checker (commonroad-drivability-checker)
- **Observations:** scenario objects
- **Actions:** trajectory
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** own XML scenario + vehicle models; SUMO coupling
- **Robots:** ego vehicle
- **Definition files:** scenario XML (lanelets, obstacles, planning problem)
- **Assets come from:** hand-made

One XML a scenario: lanelet network, static and dynamic obstacles with trajectories or prediction sets, and planning problems (initial state, goal region). `commonroad-io` reads and writes it; the drivability checker tests collisions and feasibility.

commonroad-io BSD-3; scenarios carry per-file licences.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(native files). Pure geometry and kinematics: an agent can write scenario XML and a verifier that checks a submitted trajectory for collision, goal and kinematic limits, all in `sandbox.run`, if commonroad-io is added to the image.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/commonroad/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Published solutions for ten scenarios must pass the re-authored verifier with the same cost.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/CommonRoad/commonroad-io
- Paper: IV 2017
- Licence of code: BSD-3-Clause
- Licence of assets: hand-made + recorded (NGSIM, highD derived)
- Licence of data: BSD / per-scenario
- Files read: `README`; `LICENSE.txt`

## Not available yet

- commonroad-io and its drivability checker are not in the image (engine, effort S; commonroad-io (BSD-3-Clause)).

What it needs, in one line: commonroad-io and its drivability checker are not in the image

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
