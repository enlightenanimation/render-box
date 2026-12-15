---
name: bench2drive
title: Bench2Drive
description: 220 short CARLA routes, one of 44 scenario types each, with an expert dataset.
aliases: driving closed-loop
systems: road-vehicle-and-driving
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: CC BY-NC-ND 4.0 (code); CARLA assets (assets); about 2M annotated frames from an RL expert; 1,100 training routes (README) (data)
---
# Bench2Drive

## What it measures

220 short CARLA routes, one of 44 scenario types each, with an expert dataset. CC BY-NC-ND 4.0.

- **Tasks:** 220
- **Success check:** driving score and success rate over 220 short routes, one of 44 scenario types each, plus skill scores
- **Observations:** multi-camera, lidar
- **Actions:** steer, throttle, brake
- **Language instructions:** no
- **Demonstrations:** expert logs

## Environment

- **Engine:** CARLA
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** ego car
- **Definition files:** CARLA leaderboard route XML and scenario classes
- **Assets come from:** hand-made towns

CARLA leaderboard route XML and scenarios.

CARLA towns.

## Build it in Render Box

Verdict: **needs an engine**. `needs an engine`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files, once an engine runs them*.

1. As `carla-leaderboard`. The licence forbids derivatives: write our own routes of the same 44 types.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/bench2drive/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

As `carla-leaderboard`.

## Sources

- Code: https://github.com/Thinklab-SJTU/Bench2Drive
- Paper: https://arxiv.org/abs/2406.03877
- Licence of code: CC BY-NC-ND 4.0
- Licence of assets: CARLA assets
- Licence of data: about 2M annotated frames from an RL expert; 1,100 training routes (README)
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Driving engine: road network, traffic agents, vehicle model and traffic-rule checks at city scale (engine, L).
- Road and scenario writers: OpenDRIVE maps, route or OpenSCENARIO XML, MetaDrive block sequences, ScenarioNet scenes (format exporter, M).

What it needs, in one line: Driving engine: road network, traffic agents, vehicle model and traffic-rule checks at city scale; Road and scenario writers: OpenDRIVE maps, route or OpenSCENARIO XML, MetaDrive block sequences, ScenarioNet scenes

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
