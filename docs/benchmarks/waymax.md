---
name: waymax
title: Waymax and the Waymo Sim Agents challenge
description: A JAX multi-agent driving simulator over the Waymo Open Motion Dataset (NeurIPS 2023), and the yearly challenge that scores how realistic simulated agents are.
aliases: driving multi-agent, waymax
systems: road-vehicle-and-driving
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Waymax non-commercial licence (code); Waymo Open Motion Dataset (non-commercial) (assets); over 100,000 logged scenes (data)
---
# Waymax and the Waymo Sim Agents challenge

## What it measures

A JAX multi-agent driving simulator over the Waymo Open Motion Dataset (NeurIPS 2023), and the yearly challenge that scores how realistic simulated agents are.

- **Tasks:** unclear
- **Success check:** overlap, off-road, route progress, log divergence; Sim Agents scores realism likelihoods
- **Observations:** object tracks and road graph
- **Actions:** acceleration and steering, or waypoints
- **Language instructions:** no
- **Demonstrations:** logs

## Environment

- **Engine:** own JAX simulator
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** vehicles, pedestrians, cyclists
- **Definition files:** scenario protos from the dataset
- **Assets come from:** recorded

`waymax/env/base_environment.py` and `waymax/datatypes/` hold a scenario as arrays (trajectories, roadgraph points, traffic lights) read from TFRecords; `waymax/metrics/` has overlap, offroad, route and log-divergence metrics.

Code under a Waymax licence (non-commercial); data under the Waymo Open Dataset licence.

## Build it in Render Box

Verdict: **blocked**. blocked.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(native files). Same position as nuPlan: geometry-only scenarios could be generated, the licensed logs cannot.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/waymax/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Not reproducible without the data.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/waymo-research/waymax
- Paper: https://arxiv.org/abs/2310.08710
- Licence of code: Waymax non-commercial licence
- Licence of assets: Waymo Open Motion Dataset (non-commercial)
- Licence of data: over 100,000 logged scenes
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Environments are recorded real driving logs under non-commercial licences (licence, effort L; ScenarioNet description format filled with generated scenarios).
- No road-scale world: road network, traffic agents and traffic-rule criteria (engine, effort L; MetaDrive (Apache-2.0), esmini, SUMO).

What it needs, in one line: Environments are recorded real driving logs under non-commercial licences; No road-scale world: road network, traffic agents and traffic-rule criteria

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
