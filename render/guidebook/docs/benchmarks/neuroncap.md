---
name: neuroncap
title: NeuroNCAP
description: Safety-critical tests for end-to-end planners (ECCV 2024): a neural reconstruction of a nuScenes scene is edited to put a vehicle in the ego path (stationary, frontal, side) and the planner is scored on avoided or softened impact.
aliases: driving safety-critical
systems: road-vehicle-and-driving
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); real (assets); nuScenes non-commercial (data)
---
# NeuroNCAP

## What it measures

Safety-critical tests for end-to-end planners (ECCV 2024): a neural reconstruction of a nuScenes scene is edited to put a vehicle in the ego path (stationary, frontal, side) and the planner is scored on avoided or softened impact.

- **Success check:** NCAP-style score from impact speed, collision rate
- **Observations:** rendered cameras
- **Actions:** trajectory
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** NeuRF (NeuRAD) rendering of nuScenes
- **Robots:** ego vehicle
- **Definition files:** neuro_ncap/ scenario definitions (stationary, frontal, side)
- **Assets come from:** real2sim reconstruction

Scenario definitions in the repository choose the scene, the actor to move and its path; rendering is NeuRAD in a container; the score follows Euro NCAP impact-speed bands.

nuScenes data (non-commercial); code MIT.

## Build it in Render Box

Verdict: **blocked**. blocked.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). As HUGSIM.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/neuroncap/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Not reproducible without nuScenes.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/atonderski/neuro-ncap
- Paper: arxiv:2404.07762
- Licence of code: MIT
- Licence of assets: real
- Licence of data: nuScenes non-commercial
- Files read: `README`; `LICENSE`

## Not available yet

- Splat scenes are not rendered inside the simulation loop as camera observations (engine, effort M; gsplat or Brush render per step composited with MuJoCo).
- Environments are recorded real driving logs under non-commercial licences (licence, effort L; ScenarioNet description format filled with generated scenarios).
- No road-scale world: road network, traffic agents and traffic-rule criteria (engine, effort L; MetaDrive (Apache-2.0), esmini, SUMO).

What it needs, in one line: Splat scenes are not rendered inside the simulation loop as camera observations; Environments are recorded real driving logs under non-commercial licences

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
