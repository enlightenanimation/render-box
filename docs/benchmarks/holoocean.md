---
name: holoocean
title: HoloOcean
description: An underwater simulator on Unreal (BYU, 2022) known for its imaging, profiling and sidescan sonar models, with hovering and torpedo AUVs and surface vessels.
aliases: marine
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: unread (code); own UE worlds (binary), MIT code, Epic EULA engine (assets); none (data)
---
# HoloOcean

## What it measures

An underwater simulator on Unreal (BYU, 2022) known for its imaging, profiling and sidescan sonar models, with hovering and torpedo AUVs and surface vessels.

- **Success check:** none (scenario JSON; tasks user-defined)
- **Observations:** imaging/profiling/sidescan sonar, DVL, camera, IMU
- **Actions:** thrusters / fins
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Unreal Engine 4/5 (Holodeck fork)
- **Robots:** HoveringAUV, TorpedoAUV, surface vessel
- **Definition files:** client/src/holoocean scenario JSON (world, agents, sensors)
- **Assets come from:** hand-made

A scenario JSON names the packaged world, agents, sensors and their sockets and rates; the worlds are prebuilt Unreal binaries. There are no built-in tasks.

Client code MIT; worlds are binaries; the engine fork needs an Epic-linked account and is not public on GitHub.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Nothing comparable today.

## Checks

None proposed.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/byu-holoocean/holoocean-docs
- Paper: ICRA 2022
- Licence of code: unread
- Licence of assets: own UE worlds (binary), MIT code, Epic EULA engine
- Licence of data: none

## Not available yet

- No water: buoyancy, added mass, waves, sonar and acoustic sensors (engine, effort L; Stonefish (GPL-3.0), Gazebo Sim buoyancy and wave plugins).
- No city-scale photoreal outdoor world for flight or driving cameras (asset source, effort L; Infinigen and Blender for generated terrain; splat.train from aerial footage).

What it needs, in one line: No water: buoyancy, added mass, waves, sonar and acoustic sensors; No city-scale photoreal outdoor world for flight or driving cameras

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
