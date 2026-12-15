---
name: nuplan
title: nuPlan
description: The closed-loop planning benchmark on 1,300 hours of real logs (Motional): the planner's trajectory is tracked in a 2D simulator with other agents replayed or reactive (IDM).
aliases: driving log-replay
systems: road-vehicle-and-driving
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); maps and logs CC BY-NC-SA 4.0 (from memory) (assets); 1,300 hours of logs (data)
---
# nuPlan

## What it measures

The closed-loop planning benchmark on 1,300 hours of real logs (Motional): the planner's trajectory is tracked in a 2D simulator with other agents replayed or reactive (IDM). Scores combine collision, drivable area, direction, progress, time-to-collision and comfort.

- **Tasks:** unclear
- **Success check:** closed-loop score from collisions, drivable area, progress, comfort
- **Observations:** tracked objects, maps
- **Actions:** trajectory
- **Language instructions:** no
- **Demonstrations:** logs

## Environment

- **Engine:** own closed-loop log simulator
- **Scenes:** 4
- **Objects:** unclear
- **Robots:** ego car
- **Definition files:** scenario database queries plus Hydra configs
- **Assets come from:** recorded

A scenario is a slice of a log database plus a map: `nuplan/planning/scenario_builder/nuplan_db/nuplan_scenario.py`. Metrics are classes in `nuplan/planning/metrics/evaluation_metrics/common/`; Hydra configs under `nuplan/planning/script/config/simulation/` choose open-loop, closed-loop non-reactive or reactive.

Devkit Apache-2.0; data and maps under the nuPlan licence, non-commercial.

## Build it in Render Box

Verdict: **blocked**. blocked.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(native files). No physics is needed: a scenario is agents' boxes over time on a lane graph. An agent could write synthetic scenarios (lane graph, tracks, traffic lights) in `sandbox.run`, but there is no writer for the log database and map formats, and the benchmark's value is that its logs are real.

## Checks

Not reproducible without the licensed logs; a synthetic set would be checked by running the PDM-Closed planner and comparing its score distribution.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/motional/nuplan-devkit
- Paper: https://arxiv.org/abs/2106.11810
- Licence of code: Apache-2.0
- Licence of assets: maps and logs CC BY-NC-SA 4.0 (from memory)
- Licence of data: 1,300 hours of logs
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Environments are recorded real driving logs under non-commercial licences (licence, effort L; ScenarioNet description format filled with generated scenarios).
- No road-scale world: road network, traffic agents and traffic-rule criteria (engine, effort L; MetaDrive (Apache-2.0), esmini, SUMO).
- No writer for the nuPlan log database and map format (format exporter, effort M; ScenarioNet converters).

What it needs, in one line: Environments are recorded real driving logs under non-commercial licences; No road-scale world: road network, traffic agents and traffic-rule criteria

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
