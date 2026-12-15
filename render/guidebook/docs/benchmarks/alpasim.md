---
name: alpasim
title: AlpaSim
description: NVIDIA's open closed-loop simulator for driving policies (2025) as microservices: neural sensor rendering (NuRec), traffic, controller and vehicle model, and a metrics service; used with the Alpamayo models.
aliases: driving sensor-sim closed-loop
systems: road-vehicle-and-driving
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: Apache-2.0 (code); NVIDIA PhysicalAI-AV scenes (NVIDIA licence) (assets); NVIDIA licence (data)
---
# AlpaSim

## What it measures

NVIDIA's open closed-loop simulator for driving policies (2025) as microservices: neural sensor rendering (NuRec), traffic, controller and vehicle model, and a metrics service; used with the Alpamayo models.

- **Success check:** collision, offroad, progress metrics in eval service
- **Observations:** rendered cameras
- **Actions:** trajectory
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** NuRec neural reconstruction (NVIDIA) microservices
- **Robots:** ego vehicle
- **Definition files:** src/ runtime, wizard config yaml; USDZ scenes
- **Assets come from:** real2sim reconstruction

A wizard configuration YAML selects scenes (USDZ reconstructions), services and rollout counts; metrics are collision, off-road and progress.

Code Apache-2.0; scenes from NVIDIA's Physical AI dataset under its own licence; the renderer is an NVIDIA container.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). As HUGSIM.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/alpasim/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

None proposed.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/NVlabs/alpasim
- Paper: github
- Licence of code: Apache-2.0
- Licence of assets: NVIDIA PhysicalAI-AV scenes (NVIDIA licence)
- Licence of data: NVIDIA licence
- Files read: `README`; `LICENSE`

## Not available yet

- Splat scenes are not rendered inside the simulation loop as camera observations (engine, effort M; gsplat or Brush render per step composited with MuJoCo).
- No road-scale world: road network, traffic agents and traffic-rule criteria (engine, effort L; MetaDrive (Apache-2.0), esmini, SUMO).
- Environments are recorded real driving logs under non-commercial licences (licence, effort L; ScenarioNet description format filled with generated scenarios).

What it needs, in one line: Splat scenes are not rendered inside the simulation loop as camera observations; No road-scale world: road network, traffic agents and traffic-rule criteria

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
