---
name: airsim
title: AirSim (and Colosseum, Project AirSim successors)
description: Microsoft's photoreal drone and car simulator on Unreal (2017, archived 2022, continued as Colosseum).
aliases: airsim, drone/car photoreal sim
systems: drone-and-aerial-vehicle
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); Unreal Marketplace environments under Epic terms (assets); none (data)
---
# AirSim (and Colosseum, Project AirSim successors)

## What it measures

Microsoft's photoreal drone and car simulator on Unreal (2017, archived 2022, continued as Colosseum). It is the world under AerialVLN, TravelUAV and several drone-racing challenges.

- **Tasks:** unclear
- **Success check:** none built in; NeurIPS 2019 Game of Drones scored gate passes and lap time
- **Observations:** cameras, lidar, IMU
- **Actions:** velocity, attitude or low-level commands
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Unreal Engine or Unity
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** quadrotor, car
- **Definition files:** Unreal plugin with a settings.json and an RPC client
- **Assets come from:** hand-made Unreal maps

A `settings.json` (vehicles, sensors, cameras) plus an Unreal level; tasks are scripts against the RPC client in `PythonClient/`.

Code MIT; environments are Unreal projects under Epic and marketplace terms.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Flight dynamics are reachable in MuJoCo; the photoreal city is not. Blender can render stills of a generated city, not thousands of frames a second.

## Checks

None proposed: there is no task suite of its own.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/microsoft/AirSim
- Paper: https://arxiv.org/abs/1705.05065
- Licence of code: MIT
- Licence of assets: Unreal Marketplace environments under Epic terms
- Licence of data: none
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- No city-scale photoreal outdoor world for flight or driving cameras (asset source, effort L; Infinigen and Blender for generated terrain; splat.train from aerial footage).
- No rotor, drag or downwash model as an operation; only MJCF actuators and MuJoCo's fluid forces (engine, effort S; MuJoCo thrust actuators and fluid model; gym-pybullet-drones dynamics equations).
- No lidar or radar model and no fast long-range outdoor camera rendering (engine, effort M; MuJoCo rangefinder arrays, Madrona, Blender for stills).

What it needs, in one line: large outdoor or underwater world with its sensors

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
27. Household equivalent on MuJoCo, or ProcTHOR house JSON out using AI2-THOR's asset ids (exporter, effort L)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
