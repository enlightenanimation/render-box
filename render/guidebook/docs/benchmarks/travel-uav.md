---
name: travel-uav
title: OpenUAV / TravelUAV
description: Language-guided drone navigation with real 6-degree-of-freedom flight (ICLR 2025): 12k trajectories in 22 Unreal scenes with 89 target objects, plus an assistant that gives hints.
aliases: UAV VLN, realistic flight, travel uav
systems: drone-and-aerial-vehicle
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: no SPDX licence detected by GitHub (none) (code); 22 UE scenes, 89 objects (assets); research (data)
---
# OpenUAV / TravelUAV

## What it measures

Language-guided drone navigation with real 6-degree-of-freedom flight (ICLR 2025): 12k trajectories in 22 Unreal scenes with 89 target objects, plus an assistant that gives hints.

- **Success check:** SR, OSR, NE, SPL within 20 m
- **Observations:** 5 RGB-D views
- **Actions:** trajectory waypoints
- **Language instructions:** yes
- **Demonstrations:** 12k trajectories

## Environment

- **Engine:** AirSim + UE4
- **Robots:** quadrotor 6-dof
- **Definition files:** airsim_plugin/ + JSON episode files
- **Assets come from:** hand-made

Episode JSON (scene, start pose, target object and description, reference path) against packaged Unreal environments through an AirSim plugin; success is ending within 20 m of the target.

Unreal scenes as binaries (marketplace assets); no recognised code licence.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Flight in MuJoCo is reachable; the outdoor scenes are not.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/travel-uav/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

None proposed.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/prince687028/TravelUAV
- Paper: arxiv:2410.07087
- Licence of code: no SPDX licence detected by GitHub (none)
- Licence of assets: 22 UE scenes, 89 objects
- Licence of data: research
- Files read: `README`; `(root listing)`

## Not available yet

- No city-scale photoreal outdoor world for flight or driving cameras (asset source, effort L; Infinigen and Blender for generated terrain; splat.train from aerial footage).
- No rotor, drag or downwash model as an operation; only MJCF actuators and MuJoCo's fluid forces (engine, effort S; MuJoCo thrust actuators and fluid model; gym-pybullet-drones dynamics equations).
- No lidar or radar model and no fast long-range outdoor camera rendering (engine, effort M; MuJoCo rangefinder arrays, Madrona, Blender for stills).

What it needs, in one line: No city-scale photoreal outdoor world for flight or driving cameras; No rotor, drag or downwash model as an operation; only MJCF actuators and MuJoCo's fluid forces

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
