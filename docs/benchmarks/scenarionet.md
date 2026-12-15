---
name: scenarionet
title: ScenarioNet
description: A common description for driving scenarios (NeurIPS 2023) with converters from Waymo, nuPlan, nuScenes, Argoverse 2 and Lyft, replayed in MetaDrive for closed-loop tests.
aliases: driving scenario format
systems: road-vehicle-and-driving
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); converted Waymo, nuPlan, nuScenes, Argoverse2, Lyft (their licences) (assets); source licences (data)
---
# ScenarioNet

## What it measures

A common description for driving scenarios (NeurIPS 2023) with converters from Waymo, nuPlan, nuScenes, Argoverse 2 and Lyft, replayed in MetaDrive for closed-loop tests.

- **Success check:** as MetaDrive
- **Observations:** as MetaDrive
- **Actions:** as MetaDrive
- **Language instructions:** no
- **Demonstrations:** real logs

## Environment

- **Engine:** MetaDrive
- **Robots:** ego vehicle
- **Definition files:** unified Scenario Description dict pickles; scenarionet/converter/*
- **Assets come from:** real logs

A scenario is one pickled dictionary defined in `metadrive/scenario/scenario_description.py`: `tracks` (per object type, state arrays), `map_features` (lane polylines), `dynamic_map_states` (lights), `metadata`. Converters live in `scenarionet/converter/`.

Code Apache-2.0; converted data keep their source licences.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(native files). The best native target for driving: the dictionary is plain data an agent can write in `sandbox.run` with no licensed logs. Running it still needs MetaDrive.

## Checks

Generated scenarios must pass ScenarioNet's own sanity check and replay in MetaDrive without error.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/metadriverse/scenarionet
- Paper: arxiv:2306.12241
- Licence of code: Apache-2.0
- Licence of assets: converted Waymo, nuPlan, nuScenes, Argoverse2, Lyft (their licences)
- Licence of data: source licences
- Files read: `README`; `LICENSE`

## Not available yet

- No road-scale world: road network, traffic agents and traffic-rule criteria (engine, effort L; MetaDrive (Apache-2.0), esmini, SUMO).

What it needs, in one line: No road-scale world: road network, traffic agents and traffic-rule criteria

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
