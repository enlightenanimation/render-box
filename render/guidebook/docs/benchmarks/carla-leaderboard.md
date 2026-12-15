---
name: carla-leaderboard
title: CARLA Autonomous Driving Leaderboard
description: The closed-loop driving standard: an agent with cameras, lidar, radar, GNSS and IMU drives routes through CARLA towns while scenarios fire (cut-ins, blocked intersections, hard brakes, crossing bicycles, construction).
aliases: carla leaderboard, driving closed-loop
systems: road-vehicle-and-driving
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); CARLA assets CC BY 4.0; Unreal Engine under Epic's licence (assets); none in the leaderboard; public driving logs elsewhere (data)
---
# CARLA Autonomous Driving Leaderboard

## What it measures

The closed-loop driving standard: an agent with cameras, lidar, radar, GNSS and IMU drives routes through CARLA towns while scenarios fire (cut-ins, blocked intersections, hard brakes, crossing bicycles, construction). CARLA code MIT, assets CC BY 4.0, on Unreal Engine; 14,814 stars.

- **Tasks:** unclear
- **Success check:** driving score = route completion x infraction penalty, a product of per-infraction factors in PENALTY_VALUE_DICT; per route score_route, score_penalty, score_composed (leaderboard/utils/statistics_manager.py)
- **Observations:** cameras, lidar, radar, GNSS, IMU, speedometer, optional HD map
- **Actions:** steer, throttle, brake
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** CARLA on Unreal Engine
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** ego car with a chosen sensor suite
- **Definition files:** routes as XML (data/routes_training.xml, routes_validation.xml, routes_devtest.xml: a town, waypoints, weather, scenario triggers) + scenario classes in leaderboard/scenarios/*.py on scenario_runner + an agent class from autoagents/autonomous_agent.py; towns are Unreal maps with OpenDRIVE road files
- **Assets come from:** hand-made towns

`data/routes_training.xml`, `routes_validation.xml`, `routes_devtest.xml`: a route names a town, waypoints, weather and scenario triggers. Scenario classes in `leaderboard/scenarios/*.py` on `scenario_runner`. The agent subclasses `autoagents/autonomous_agent.py`. `leaderboard/utils/statistics_manager.py` computes `score_route`, `score_penalty` (a product of per-infraction factors from `PENALTY_VALUE_DICT`) and `score_composed`.

Hand-made Unreal towns with OpenDRIVE road files.

## Build it in Render Box

Verdict: **needs an engine**. `needs an engine`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files, once an engine runs them*.

1. Road network as an OpenDRIVE file written by a program; buildings and props from Blender.
2. Route XML and scenario parameters are plain text an agent can write today.
3. No operation steps traffic, a vehicle model or the sensors: CARLA needs a GPU Unreal server.
4. A kinematic stand-in (bicycle-model ego, scripted actors, rule checks in `sandbox.run`) covers the scoring logic only.

### Worked example: one CARLA Leaderboard route as a Render Box environment package (scenario and scorer only)

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/env.json, env/route.xml, env/sensors.json, env/task.json, hidden/success.json,
   hidden/eval.json, hidden/score.py]}`: the scenario is stored and versioned like any other world.
2. `sandbox.run`: a script parses `env/route.xml` (xml.etree), checks every scenario's trigger point lies
   within a few metres of the waypoint polyline, and draws the route top-down with matplotlib.
3. `sandbox.run`: `hidden/score.py` on three hand-written event lists (a clean run: 100; one vehicle collision
   at full completion: 58.8; a red light and a stop sign at 80 %: 48.5) to prove the arithmetic.
4. Not possible today: driving the route. It needs a CARLA server (a GPU machine with Unreal Engine and the
   town's content), the leaderboard evaluator and the agent's Docker image.

#### Covers

The route file as the benchmark reads it (town, weather keyframes along the route, waypoints, scenario types
with trigger points and parameters), the sensor declaration's shape, and the driving score: route completion
times the infraction penalty with the published penalty values.

#### Leaves out

The simulator, the town, traffic and pedestrians, the 38 scenario types' behaviour (ScenarioRunner's
py_trees), the agent interface at run time, the sensor limits check, the map track, and the hidden test routes.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/carla-leaderboard/`.

## Checks

Routes and scenarios we write load in CARLA's own `leaderboard_evaluator.py`; a reference agent (for example the public garage baselines) scores the same driving score on an original route and on its regenerated copy.

### Prove it, step by step

1. What can be proved today is the geometry and the files: `physics.run` with `measures` penetration, energy, limits and speed on every scene you made, and the package's own verifier scoring the empty submission 0 and its oracle 1 (`render ale lint` after `render ale export`).
2. Equivalence with the original cannot be claimed: its engine is not carried and no equivalent task runs the same dynamics. Say so in the task's notes.

## Sources

- Code: https://github.com/carla-simulator/leaderboard
- Paper: https://arxiv.org/abs/1711.03938
- Licence of code: MIT
- Licence of assets: CARLA assets CC BY 4.0; Unreal Engine under Epic's licence
- Licence of data: none in the leaderboard; public driving logs elsewhere
- Files read: `leaderboard/utils/statistics_manager.py`; `tree: data/routes_*.xml and leaderboard/scenarios/`

Bench2Drive (CC BY-NC-ND) and DI-drive reuse the same files.

## Not available yet

- Driving engine: road network, traffic agents, vehicle model and traffic-rule checks at city scale (engine, L).
- Road and scenario writers: OpenDRIVE maps, route or OpenSCENARIO XML, MetaDrive block sequences, ScenarioNet scenes (format exporter, M).
- Batched camera rendering for vision policies (thousands of frames a second) (scale, L).

What it needs, in one line: Driving engine: road network, traffic agents, vehicle model and traffic-rule checks at city scale; Road and scenario writers: OpenDRIVE maps, route or OpenSCENARIO XML, MetaDrive block sequences, ScenarioNet scenes

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
