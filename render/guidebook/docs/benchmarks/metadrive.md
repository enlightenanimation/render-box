---
name: metadrive
title: MetaDrive and ScenarioNet
description: An open driving simulator (TPAMI 2022) that composes endless maps from road blocks and also replays real scenarios through ScenarioNet's common description.
aliases: driving procedural + real replay, metadrive
systems: road-vehicle-and-driving
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); Apache-2.0 for own assets (vehicle models' terms not read); converted Waymo, nuScenes and nuPlan scenes keep their datasets' non-commercial terms (assets); ScenarioNet converts public driving logs (data)
---
# MetaDrive and ScenarioNet

## What it measures

An open driving simulator (TPAMI 2022) that composes endless maps from road blocks and also replays real scenarios through ScenarioNet's common description. Light enough for RL at around a thousand steps a second.

- **Tasks:** unclear
- **Success check:** arrive_dest flag, with out_of_road and crash flags as failures; reward from progress and speed; safe env adds cost (envs/metadrive_env.py done_function, reward_function)
- **Observations:** lidar-like vectors, top-down or RGB images
- **Actions:** steering and throttle
- **Language instructions:** no
- **Demonstrations:** none native

## Environment

- **Engine:** Panda3D with Bullet
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** ego vehicle, up to dozens of agents in MARL maps
- **Definition files:** envs/metadrive_env.py config dict (map as a block sequence string or a count of random blocks, traffic_density, start_seed, num_scenarios); procedural maps from road blocks (straight, curve, ramp, roundabout, intersection, ...); scenario_env.py replays real scenes from the ScenarioNet format; marl_envs/ has roundabout, intersection, tollgate, bottleneck, parking lot
- **Assets come from:** procedural maps; recorded scenes

`metadrive/envs/metadrive_env.py` (config, reward, done function with `arrive_dest`, `crash`, `out_of_road`), procedural blocks in `metadrive/component/pgblock/` (straight, ramp, roundabout, intersection, bottleneck) assembled by a seed, and `metadrive/scenario/scenario_description.py` for recorded scenarios.

Code Apache-2.0; own assets shipped with it.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(native files). The most reachable driving target: a map is a seed and a block sequence in a config dict, and a scenario is a plain dictionary, both writable from `sandbox.run`. Running it needs MetaDrive itself (Panda3D and Bullet), which the image does not carry and whose build refuses a second simulator.

### Worked example: MetaDrive's default task as a Render Box environment package (an equivalent, not the engine)

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/env.json, env/map.json, env/env.py, env/task.json, hidden/*, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`.
2. `sandbox.run`: a script imports `env.py` (Gymnasium 1.4 and NumPy are in the image), runs
   `gymnasium.utils.env_checker.check_env`, drives a pure-pursuit law over the lookahead points and writes a
   top-down picture of the road and the driven path with matplotlib.
3. `sandbox.run`: the pure-pursuit law exported to `hidden/reference/policy.onnx` (a small fixed network fitted
   to it), then `hidden/verify.py` on a zero policy (expected 0: the car does not move) and on the reference.
4. `world_export`, `render ale export task.rwb`, `render ale lint`.

`physics.run` has no part here: there is no MJCF. That is the finding.

#### Covers

The task's shape: a road of blocks with 3 lanes of 3.5 m, a random spawn lane, steering and throttle in
[-1, 1], reward = progress + 0.1 × relative speed with +10 on arrival and -5 on leaving the road, episode end
on arrival or leaving the road, 1,000 steps, success rate as the metric.

#### Leaves out

Almost everything that makes MetaDrive a simulator: Bullet vehicle dynamics, traffic vehicles (density 0.1) and
their crashes, the block set beyond straight and curve (ramps, roundabouts, intersections, tollgates) and the
procedural draw of a new map a seed, lidar (240 lasers), side and lane-line detectors, the navigation vector,
camera observations, real-scenario replay through ScenarioNet (nuScenes, Waymo, nuPlan), multi-agent and
safe-RL variants.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/metadrive/`.

## Checks

Run MetaDrive's built-in IDM expert on 100 generated maps and compare arrival rate with stock maps of the same block count.

Read through `gh api` on 13 Dec 2026; nothing was run.

### Prove it, step by step

1. What can be proved today is the geometry and the files: `physics.run` with `measures` penetration, energy, limits and speed on every scene you made, and the package's own verifier scoring the empty submission 0 and its oracle 1 (`render ale lint` after `render ale export`).
2. Equivalence with the original cannot be claimed: its engine is not carried and no equivalent task runs the same dynamics. Say so in the task's notes.

## Sources

- Code: https://github.com/metadriverse/metadrive
- Paper: https://arxiv.org/abs/2109.12674
- Licence of code: Apache-2.0
- Licence of assets: Apache-2.0 for own assets (vehicle models' terms not read); converted Waymo, nuScenes and nuPlan scenes keep their datasets' non-commercial terms
- Licence of data: ScenarioNet converts public driving logs
- Files read: `README.md`; `tree: metadrive/envs/`

## Not available yet

- No road-scale world: road network, traffic agents and traffic-rule criteria (engine, effort L; MetaDrive (Apache-2.0), esmini, SUMO).
- The image refuses a second simulator in the interpreter; MetaDrive needs its own image row (engine, effort M; MetaDrive (Apache-2.0)).

What it needs, in one line: No road-scale world: road network, traffic agents and traffic-rule criteria; The image refuses a second simulator in the interpreter; MetaDrive needs its own image row

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
