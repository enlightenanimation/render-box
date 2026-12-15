---
name: road-vehicle-and-driving
title: Road vehicle and driving
description: - **Vehicle dynamics study**: one car, its tyres, suspension and driveline (step steer, lane   change, braking, lap time). The customer is an engineer or a Formula Student team. - **Path tracking and planning**: one car following a path or parking (pure pursuit, Stanley, MPC,   hybrid A*). - **Racing**: a small or full-size car at the friction limit (F1TENTH, racing lines).
aliases: car simulation, vehicle dynamics, autonomous driving simulation, tyre model, bicycle model, self-driving scenario, lane change, suspension, 车辆仿真
---

# Road vehicle and driving

- **Vehicle dynamics study**: one car, its tyres, suspension and driveline (step steer, lane   change, braking, lap time). The customer is an engineer or a Formula Student team. - **Path tracking and planning**: one car following a path or parking (pure pursuit, Stanley, MPC,   hybrid A*). - **Racing**: a small or full-size car at the friction limit (F1TENTH, racing lines). - **Driving scenario**: an ego car among traffic on a road network, judged by collisions, progress   and comfort. - **Truck, trailer, motorcycle, off-road and tracked vehicles**: other bodies with the same tools   (Chrono covers them). - Traffic flow of many cars belongs to `Crowds, traffic and agents`; small differential-drive robots   to `Wheeled and tracked robot`.

## Sub-kinds

| Sub-kind | Examples | What defines it | Parameters that decide it | Verify by | Toolkits |
|---|---|---|---|---|---|
| Kinematic car | low-speed, parking | wheelbase 2.5 to 3 m, steer limit 0.5 to 0.6 rad | valid under about 5 m/s; no slip | path and footprint clearance | NumPy; PythonRobotics (MIT) |
| Dynamic single-track car | lane changes, handling | mass 1,200 to 2,000 kg, yaw inertia, cornering stiffness 60 to 120 kN/rad per axle | tyre model (linear, then Pacejka); friction 0.3 wet to 1.0 dry | lateral acceleration, yaw rate response, understeer gradient | NumPy; CommonRoad models once the licence is read |
| Multibody vehicle | suspension, load transfer, off-road | four wheels, suspension links, tyres | spring and damper rates, anti-roll, tyre contact | roll angle, wheel loads | Project Chrono vehicle (BSD-3-Clause) as vehicle.run (not available yet) |
| Racing car | limit handling, laps | friction circle used fully; aero downforce | tyre peak and fall-off; racing line | lap time, friction use | F1TENTH gym (MIT) for 1:10 scale |
| Scenario driving with traffic | other agents, signals, maps | map format (OpenDRIVE, lanelets), agent models | time headway 1 to 2 s, IDM parameters | arrival, crash, off-road, comfort | MetaDrive (Apache-2.0), highway-env (MIT) |
| Truck and trailer | articulated vehicles | hitch joint, off-tracking | hitch angle limit; jack-knife when reversing | swept path, hitch angle | kinematic model by hand; Chrono |

## Representation

- Kinematic bicycle: pose, speed, wheelbase, steering.
- Dynamic single-track: adds lateral speed and yaw rate with a tyre curve (linear, Pacejka).
- Multibody vehicle: JSON templates for suspension, steering, tyres and powertrain (Chrono).
- Roads: OpenDRIVE (`.xodr`); scenarios: OpenSCENARIO (`.xosc`), Scenic programs, MetaDrive seeds
  or ScenarioNet records; a racing track as a centre line with widths.
- A path: waypoints with speed; a tyre: Pacejka coefficients or a `.tir` file.

## Engines

1. **`sandbox.run`** (today): a NumPy bicycle model and a tracking law in a script. That is all.
2. **`physics.control`** (today): a MuJoCo car is a toy. MuJoCo has no tyre model: wheel contact
   is Coulomb friction on a cylinder or sphere, so slip angles and the friction circle are wrong.
   Good for a rover on rough ground, not for vehicle dynamics.
3. Not there yet: F1TENTH Gym and HighwayEnv (small, CPU), MetaDrive (scenarios with traffic,
   headless), Project Chrono's vehicle module (real tyre and suspension models), esmini (standard
   scenario playback), CasADi and acados for MPC.

## Parameters

| Parameter | Typical value |
| --- | --- |
| Wheelbase | 2.5 to 2.9 m passenger car; 0.33 m at 1/10 scale |
| Mass and yaw inertia | 1,200 to 1,800 kg; 1,500 to 3,000 kg m^2 |
| Centre-of-mass height | 0.5 to 0.6 m |
| Steering limit and rate | 0.4 to 0.6 rad at the wheels; 0.4 to 3 rad/s |
| Cornering stiffness | 60,000 to 120,000 N/rad an axle |
| Pacejka shape, dry road | B 10, C 1.9, D 1.0, E 0.97 |
| Peak friction | 1.0 dry, 0.7 wet, 0.3 snow, 0.1 ice |
| Tyre relaxation length | 0.3 to 0.6 m |
| Kinematic model valid | lateral acceleration under about 0.4 g |
| Integration step | 0.01 to 0.05 s kinematic; 0.001 to 0.002 s multibody with tyres |
| Control rate | 20 to 100 Hz |
| Actuator delay | steering 0.05 to 0.2 s; brakes 0.1 to 0.3 s |
| Look-ahead for pure pursuit | 1 to 2 wheelbases at low speed, growing with speed |
| Comfort limits | longitudinal 2 to 3 m/s^2, lateral 2 to 4 m/s^2, jerk under 2 m/s^3 |

## Define the target first

Examples: "double lane change at 60 km/h without touching a cone, peak lateral acceleration
reported"; "track this path with cross-track error under 0.2 m at up to 15 m/s"; "park in a 2.5 m
by 5.5 m bay within 0.1 m and 3 degrees without collision"; "complete 20 seeded scenarios with no
collision and at least 95 % route completion". Name the model level (kinematic, single-track,
multibody), the tyre and the road friction.

## Build it

- **Tracking**: kinematic bicycle, pure pursuit or Stanley for steering, PID for speed; then the
  same controller on the single-track model to see where it breaks.
- **MPC**: single-track model in CasADi, horizon 1 to 3 s at 0.05 to 0.1 s, friction-circle
  constraint.
- **Racing line**: minimum-curvature line, forward-backward speed profile from a g-g diagram, then
  tracking.
- **Planning**: hybrid A* or a state lattice for parking; Frenet-frame sampling on roads.
- **Scenario**: MetaDrive seed or a scenario file; the ego script acts on the observation.
- **Vehicle engineering**: Chrono vehicle template with a named tyre model and standard manoeuvres.

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. A road network with its actors rides as `env/roads.json` and exports to OpenSCENARIO and OpenDRIVE text (`--to openscenario`). Nothing steps a driving package here, and neither file has been read by its own simulator.

## Verify

- **Analytic case**: constant steering gives a circle of radius wheelbase / tan(steer); the
  understeer gradient from axle loads and stiffnesses matches steady-state cornering; braking
  distance v^2 / (2 mu g).
- **Conservation**: tyre forces never leave the friction circle; static wheel loads sum to weight.
- **Convergence**: half the step, same manoeuvre: path within 0.05 m.
- **Real data**: published parameter sets for real cars (CommonRoad's three vehicles), ISO 3888
  lane-change and ISO 4138 constant-radius tests, a logged lap.
- Driving scenarios: collisions, off-road time, route completion, speed-limit and comfort
  compliance, per seed.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Steady turn of the kinematic bicycle.

**Operation.** `sandbox.run`

**Set-up.** A NumPy script integrating the kinematic bicycle (x, y, heading) with fixed speed and steering.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"wheelbase_m": 2.7, "steer_rad": 0.1, "speed_m_s": 10, "dt_s": 0.01, "integrator": "RK4", "duration_s": 20}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| turn radius | 26.91 | m | 0.1 % | R = L / tan(δ) |
| yaw rate | 0.3716 | rad/s | 0.1 % | v / R |
| lateral acceleration | 3.716 | m/s² | 0.1 % | v² / R |
| time for one full circle | 16.91 | s | 0.02 s | 2πR / v |

Also check: Number: values above, radius fitted to the path by least squares; Closure: after one circle the car is within 0.01 m of its start; Convergence: dt 0.005 s changes the radius by less than 0.01 %.

## Common failures

- Using the kinematic model at the friction limit, where it cannot slide.
- A car built from MuJoCo cylinders presented as vehicle dynamics.
- Rear-axle and centre-of-mass reference points mixed between planner and tracker.
- No steering rate limit or delay: the controller looks perfect and is unrealisable.
- Friction assumed 1.0 everywhere; no wet-road case.
- Judging a planner on one scenario seed.

## For film

A film route reads the stepped states. `physics.control` writes `out/obs.json` after each call (time, qpos, qvel, sensor data and contacts). To hand a simulated motion to a film, resample the joint positions to the film's frame rate (24, 25, 30 or 60) and state the simulation step beside it; give one visual mesh for each body as GLB, named as in the MJCF, in metres with z up; give the root pose in world space. No operation writes this hand-over package today: a script in `sandbox.run` assembles it.

## Benchmarks

- **MetaDrive and ScenarioNet** (Apache-2.0): `arrive_dest` with `out_of_road` and `crash` as failures; a cost signal in the safe variant. The one closed-loop driving suite we could run on CPU.
- **highway-env** (MIT): reward from speed, lane and collisions; goal reached for parking.
- **F1TENTH gym** (MIT) and **racing simulators**: lap time without collision.
- **CommonRoad** (BSD-3-Clause for the tools read; vehicle-model repository licence unverified): cost functions plus a feasibility and collision checker.
- **nuPlan**, **NAVSIM**, **HUGSIM**, **AlpaSim**: closed-loop scores built from collisions, drivable area, progress, time-to-collision and comfort.
- **CARLA Leaderboard**, **Bench2Drive**, **DI-drive** (CARLA on Unreal: engine gated; Bench2Drive data CC BY-NC-ND): driving score = route completion × infraction penalties.
- **GPUDrive and Nocturne** (MIT), **SMARTS** (MIT): goal reached without collision or leaving the road.
- **Waymax** (non-commercial: not usable).
What they measure: completion, collisions, off-road, comfort. What none measures: tracking error against a given line, friction-circle use.

## Toolkits

Today: nothing packaged (NumPy and SciPy only). To add: F1TENTH Gym, HighwayEnv, MetaDrive,
PythonRobotics recipes, CasADi with acados, Project Chrono (larger job), esmini, Scenic. Refused:

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### VectorSpaceLab/AREX-Skill (Apache-2.0)

**What it teaches.** Check the road before placing cars. Build the road network first with stable lane indices; for every lane check position, local coordinates, heading and on-lane tests before any vehicle is spawned.
**Mapping.** The driving sheet's build step and drive.run (not available yet) (proposed). **Loop position:** build, verify.
**Does not transfer.** highway-env training recipes.

## Not available yet

Operations this sheet names that Render Box does not have: drive.run, vehicle.run.

## Not verified

Nothing was run. The CommonRoad vehicle-models repository could not be reached through the GitHub
API on 13 Dec, so its licence and parameters are unverified. Pacejka and stiffness figures are
textbook values, not read from one repository. Whether MetaDrive's headless rendering works on the
CPU machine without a display was not tested.

## Sources

- https://www.youtube.com/watch?v=qYR7mmcwT2w (pure pursuit)
- https://github.com/AtsushiSakai/PythonRobotics · https://github.com/f1tenth/f1tenth_gym
- https://github.com/metadriverse/metadrive · https://github.com/projectchrono/chrono
- https://github.com/esmini/esmini · https://github.com/TUMFTM/trajectory_planning_helpers
- https://www.reddit.com/r/deeplearning/comments/1hh4fix/alternatives_to_carla_for_autonomous_driving/
- https://www.reddit.com/r/FSAE/comments/1kh2mmi/vehicle_dynamics_simulation_tools/
- https://github.com/VectorSpaceLab/AREX-Skill (guide read, Apache-2.0)

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/vehicle.xml` · check: `target.json` names the quantity, unit and tolerance, for example the car follows the lane within 0.2 m at 15 m/s · search: "road vehicle", "define the target", "road vehicle"
2. **Write the smallest model** · ops `physics.control` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "road vehicle representation", "driving"
3. **First test on trunk** · ops `physics.control` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the car rolls straight and stops within the page's distance · search: "first test", "lane keeping"
4. **Lay out the parts** · ops `physics.control` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `physics.control` · world `world_branch {world_id, name}` per part: `vehicle`, `road`, `driver` · check: `vehicle` writes `src/parts/vehicle.xml` (chassis, suspension and tyres); `road` writes `src/parts/road.xml` (the road and its friction); `driver` writes `src/parts/driver.py` (steering and speed control); each runs alone with trunk's settings and touches nothing else · search: "tyre", "suspension"
6. **Assemble by merge** · ops `physics.control` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "steering"
7. **Sweep on branches** · ops `physics.control` · world `world_branch {world_id, name}` per value of tyre friction (0.7, 0.9, 1.1), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "tyre friction"
8. **Verify** · ops `env.rollout`, `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "vehicle.run"
9. **For film, then tag** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "road vehicle for film", "render cache"
### Assemble by merge
Merge vehicle, then road, then driver. A MuJoCo model typed `mjcf` in `world.types.json` merges by element: different bodies, geoms and actuators from two branches both land; one attribute changed two ways (a path like `/mujoco/worldbody/body[mug]/@pos`) is a clash. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: tyre parameters are the vehicle branch's; the road surface the road branch's; gains the driver branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of tyre friction; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
