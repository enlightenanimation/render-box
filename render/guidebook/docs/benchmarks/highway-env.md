---
name: highway-env
title: highway-env
description: 2D tactical driving (highway, merge, roundabout, intersection, parking, racetrack) with kinematic cars.
aliases: driving decision-making, highway env
systems: road-vehicle-and-driving
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); MIT (assets); none (data)
---
# highway-env

## What it measures

2D tactical driving (highway, merge, roundabout, intersection, parking, racetrack) with kinematic cars. MIT; 3,353 stars.

- **Tasks:** unclear
- **Success check:** reward from speed, lane and collisions; goal reached for parking
- **Observations:** kinematic table, occupancy grid or image
- **Actions:** discrete meta-actions or continuous
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** own 2D kinematics
- **Scenes:** unclear
- **Objects:** 0
- **Robots:** ego car
- **Definition files:** Python env classes with a config dict
- **Assets come from:** procedural

Python environment classes with a config dict; no physics engine.

Drawn by code.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. Pure Python: a config or a new road layout is text; the package would run in `sandbox.run` if carried.
2. A kinematic rebuild is a few hundred lines.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/highway-env/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Same config and seed give the same return for the built-in planner.

## Sources

- Code: https://github.com/Farama-Foundation/HighwayEnv
- Licence of code: MIT
- Licence of assets: MIT
- Licence of data: none
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Driving engine: road network, traffic agents, vehicle model and traffic-rule checks at city scale (engine, L).
- Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world (format exporter, M).

What it needs, in one line: Driving engine: road network, traffic agents, vehicle model and traffic-rule checks at city scale; Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
