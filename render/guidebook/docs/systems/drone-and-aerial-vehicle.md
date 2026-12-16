---
name: drone-and-aerial-vehicle
title: Drone and aerial vehicle
description: - **Multirotor** (quadrotor, hexarotor; from a 30 g Crazyflie to a 2 kg camera drone): the common   case. Under-actuated: four thrusts control six degrees of freedom. - **Fixed-wing aircraft**: lift from wings, controlled by elevator, aileron, rudder, throttle. - **VTOL and tilt-rotor**: both regimes plus a transition. - **Aerial manipulator**: a multirotor carrying an arm.
aliases: quadrotor, quadcopter simulation, UAV, multirotor, fixed-wing aircraft, drone racing, flight controller simulation, rotor thrust model, 无人机
---

# Drone and aerial vehicle

- **Multirotor** (quadrotor, hexarotor; from a 30 g Crazyflie to a 2 kg camera drone): the common   case. Under-actuated: four thrusts control six degrees of freedom. - **Fixed-wing aircraft**: lift from wings, controlled by elevator, aileron, rudder, throttle. - **VTOL and tilt-rotor**: both regimes plus a transition. - **Aerial manipulator**: a multirotor carrying an arm. - **Rocket and thrust-vectored vehicle**: the classic PID teaching case. - **Swarm**: many vehicles with downwash between them. - Airflow itself (wings in CFD, wind tunnels) belongs to `Smoke, gas and aerodynamics`.

## Sub-kinds

| Sub-kind | Examples | What defines it | Parameters that decide it | Verify by | Toolkits |
|---|---|---|---|---|---|
| Nano and micro quadrotor | Crazyflie class | 0.03 kg, thrust-to-weight about 1.95 | motor time constant 0.072 s; attitude loop 500 Hz | position RMS, saturation | RotorPy, Crazyflow, gym-pybullet-drones |
| Mid-size multirotor | 0.5 to 5 kg camera and research drones; hexa and octo | thrust-to-weight 2 to 4 | rotor drag, battery sag, wind | path error, wind rejection | RotorPy; PX4 with Gazebo as a separate program |
| Racing drone | 5-inch racers | thrust-to-weight 5 to 10+, 20+ m/s | aerodynamic drag and motor limits dominate; body-rate control | gate passes, lap time | minimum-time planners |
| Fixed-wing aircraft | gliders, small planes | lift and drag polars, stall | airspeed, angle of attack, control surface limits | altitude and airspeed hold, turn radius | JSBSim (LGPL, separate program), AeroSandbox (MIT) |
| VTOL and tilt-rotor | quadplane, tailsitter | transition between hover and wing flight | transition airspeed and tilt schedule | altitude loss in transition | PX4 models; thin outside PX4 |
| Multi-drone and payload | swarms, slung loads | N vehicles; cable as a tendon or links | downwash ignored unless modelled; cable length and load mass | separation distance, load swing | Crazyflow batched, MuJoCo tendons |

## Representation

- A parameter dictionary for a rigid body with rotors: mass, inertia, rotor positions and spin
  directions, thrust and moment coefficients, motor time constant, drag coefficients (RotorPy).
- MJCF with thrust actuators on rotor sites (Menagerie Skydio X2, Crazyflie 2).
- JSBSim XML: aerodynamic coefficient tables, propulsion, mass balance.
- Trajectories: waypoints with times, minimum-snap polynomials, a flat-output path (x, y, z, yaw).
- A mission for a flight stack: MAVLink mission items; logs as ULog or CSV.

## Engines

1. **`physics.control`** (today): a MuJoCo drone under four held thrusts a control interval.
   Rotor drag, motor lag, battery and wind are not modelled unless the MJCF adds them; the
   operation cannot apply an external wrench.
2. **`sandbox.run`** (today): a hand-written rigid-body integrator in NumPy.
3. Not there yet: RotorPy (multirotor with aerodynamics and wind), Crazyflow (parallel, identified
   Crazyflie), JSBSim (fixed-wing), PX4 software-in-the-loop with Gazebo (the real flight stack).

## Parameters

| Parameter | Typical value (Crazyflie in RotorPy) | Larger frame |
| --- | --- | --- |
| Mass | 0.03 kg | 0.5 to 2 kg |
| Arm length | 0.043 m | 0.1 to 0.25 m |
| Inertia Ixx, Iyy, Izz | 1.43e-5, 1.43e-5, 2.89e-5 kg m^2 | 3e-3 to 3e-2 kg m^2 |
| Thrust coefficient | 2.3e-8 N/(rad/s)^2 | measure on a thrust stand |
| Yaw moment coefficient | 7.8e-10 N m/(rad/s)^2 | ratio to thrust 0.01 to 0.03 m |
| Motor time constant | 0.072 s | 0.02 to 0.05 s |
| Rotor speed limit | 2,500 rad/s | |
| Thrust-to-weight | about 1.9 | 2 to 4; racing 5 and above |
| Integration step | 0.001 to 0.002 s | same |
| Loop rates | body rate 500 Hz to 1 kHz, attitude 250 to 500 Hz, position 50 to 100 Hz | same |
| Delays | 0.01 to 0.03 s command latency; 0.005 to 0.02 s state estimate | |
| Wind | constant 0 to 5 m/s plus Dryden gusts | |
| Ground effect | noticeable below one rotor diameter | |
| Fixed-wing rate | 120 Hz (JSBSim default); trim before any test | |

## Define the target first

Examples: "follow a 1 m radius circle at 1 m/s with position error under 0.05 m RMS in a 2 m/s
crosswind"; "pass four gates in order, lap under 8 s, no collision"; "hold altitude within 0.1 m
for 60 s on a battery sag from 4.2 to 3.5 V a cell"; "fixed-wing holds 100 m and 18 m/s within 2 m
and 1 m/s". Name vehicle parameters, the controller's rates and the disturbance.

## Build it

- **Cascaded control**: position PID gives desired acceleration; that gives thrust and attitude; an
  attitude loop gives body rates; a rate loop gives torques; a mixer gives rotor speeds, clipped.
- **Geometric controller on SE(3)** with a minimum-snap trajectory (RotorPy ships both).
- **MPC** on the rigid-body model (acados, CasADi) for racing or constraints.
- **Flight stack in the loop**: PX4 SITL with lockstep, mission by MAVSDK; a container job.
- **Fixed-wing**: trim, linearise, successive loop closure (pitch to altitude, roll to heading).

## Verify

- **Conservation**: motors off in vacuum: energy and angular momentum constant.
- **Analytic case**: hover rotor speed = sqrt(m g / (4 k_eta)); for the Crazyflie numbers about
  1,790 rad/s. Free fall with linear drag reaches m g / c.
- **Convergence**: half the step; the step response overlays within 2 %.
- **Real data**: published identified models (Crazyflow's), a flight log's attitude step response,
  a fixed-wing's phugoid period against the 0.45 times airspeed rule.
- Always: no actuator saturated for more than a few steps, tilt under the limit, tracking RMS.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Hover balance and climb.

**Operation.** `physics.control`

**Set-up.** A single free body of mass 0.03 kg with four upward motor actuators on sites at the arm ends (a written MJCF, about 20 lines), no ground contact.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"timestep": 0.002, "gravity": "0 0 -9.81", "ctrl run A": "each motor 0.073575 N", "ctrl run B": "each motor 1.1 × 0.073575 N", "steps": 500}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| vertical acceleration, run A | 0.0 | m/s² | 0.001 | 4T = mg, 0.03 × 9.81 = 0.2943 N |
| height gained after 1.0 s, run B | 0.4905 | m | 1 % | z = ½ (0.1 g) t² |
| rotor speed at hover for thrust coefficient 2.3e-8 | 1788.6 | rad/s | arithmetic | ω = sqrt(mg / 4k), RotorPy Crazyflie parameters |

Also check: Number: values above; Symmetry: roll, pitch and yaw stay under 1e-6 rad with equal thrusts; Convergence: timestep 0.001 s changes the run B height by less than 0.1 %.

## Common failures

- A drone that can accelerate at 10 g because thrust has no limit and motors no lag.
- Gains tuned at the simulation rate, then run at a real loop rate.
- Yaw torque with the wrong sign for a rotor pair.
- Euler-angle controllers that flip past 90 degrees of tilt; use rotation matrices or quaternions.
- Minimum-snap segments with times too short: thrust saturates and tracking is lost.
- Wind added as a force instead of as relative airspeed, so drag is wrong.
- Fixed-wing tested without trimming first.

## For film

A film route reads the stepped states. `physics.control` writes `out/obs.json` after each call (time, qpos, qvel, sensor data and contacts). To hand a simulated motion to a film, resample the joint positions to the film's frame rate (24, 25, 30 or 60) and state the simulation step beside it; give one visual mesh for each body as GLB, named as in the MJCF, in metres with z up; give the root pose in world space. No operation writes this hand-over package today: a script in `sandbox.run` assembles it.

## Benchmarks

- **safe-control-gym** (MIT, PyBullet): quadrotor stabilisation and trajectory tracking; tracking error and constraint-violation counts. The closest to our controller row.
- **gym-pybullet-drones** (MIT): hover and multi-drone tasks; reward from distance to a hover point, truncation on tilt or leaving bounds.
- **Crazyflow** (MIT): reach, figure-eight and landing environments for a Crazyflie.
- **PyFlyt** (MIT): waypoint, hover, landing and dogfight rewards for quadrotors and fixed-wing.
- **OmniDrones** (MIT, Isaac Sim: engine gated): hover, track, fly-through, payload transport.
- **Flightmare and DodgeDrone** (MIT, Unity): distance flown through obstacles without collision.
- **Aerial Gym** (BSD-3-Clause, Isaac Gym: gated): position set-points and navigation with collision termination.
- **AirSim** (MIT, Unreal: gated): gate passes and lap time in the 2019 racing game.
- **CityNav, AerialVLN, TravelUAV**: language navigation, success as stopping within 20 m.
- **SkillsBench drone-planning-control** (Apache-2.0): an agent task with a cascaded controller to tune (found in the harvest; not in the catalogue).
What they measure: position error, gates, collisions. What none measures: thrust saturation share, hover thrust against weight.

## Toolkits

Today: MuJoCo (Menagerie drone models once vendored). To add: RotorPy, Crazyflow, JSBSim,
AeroSandbox, CasADi with acados, python-control; later a PX4 SITL plus Gazebo container. Benchmark
tasks: lsy_drone_racing, safe-control-gym. Refused: AirSim and Flightmare (Unreal, Unity),
Pegasus, Aerial Gym, OmniDrones (Isaac); ArduPilot only as a separate program (GPL-3.0).

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### benchflow-ai/skillsbench (Apache-2.0)

**What it teaches.** A cascaded multirotor controller with its failure modes. Planner turns wanted acceleration into roll and pitch targets; controller computes moments M = I (kp·e + ki·∫e + kd·(ω_des − ω)). Start near kp (100, 100, 50) with ki and kd at 0; keep attitude ki at or under 0.5 or x and y oscillate; carry the integral explicitly, never in a default argument; take dt from the sample rate.
**Mapping.** The drone controller cell. **Loop position:** build, edit.
**Does not transfer.** Their task's parameter file.

### spencerfolk/rotorpy (MIT)

**What it teaches.** The interface a multirotor operation should expose. The controller takes flat outputs (position, yaw and derivatives) and returns one dictionary holding every command level: motor speeds, thrust and moment, body rates, attitude, velocity. A batched version runs many vehicles on a GPU.
**Mapping.** dynamics.run (not available yet) multirotor mode (proposed): accept a command at any of those levels. **Loop position:** define.
**Does not transfer.** Nothing; RotorPy is MIT.

### Xiaosanti213/PX4-Autopilot-AllInOne (BSD-3-Clause)

**What it teaches.** A metric list for flight tracking. Twelve modules over a flight log; position tracking compares set-point with estimate as 3D RMS, mean and maximum error; a 0 to 100 score with grades.
**Mapping.** measure.control (not available yet) for flight: the same RMS, mean, maximum trio plus saturation share. **Loop position:** judge.
**Does not transfer.** The letter grade: we report numbers.

## Not available yet

Operations this sheet names that Render Box does not have: dynamics.run, measure.control.

## Not verified

Nothing was flown. The hover-speed figure is my arithmetic from RotorPy's file. Large-frame ranges
are general practice, not read from one source. PX4 SITL's headless lockstep run time on 16 cores
is unknown.

## Sources

- https://github.com/spencerfolk/rotorpy (`rotorpy/vehicles/crazyflie_params.py`)
- https://github.com/learnsyslab/crazyflow · https://github.com/learnsyslab/gym-pybullet-drones
- https://github.com/JSBSim-Team/jsbsim · https://github.com/PX4/PX4-Autopilot
- https://www.youtube.com/watch?v=ZMI_kpNUgJM (PID tuning on a simulated rocket)
- https://www.reddit.com/r/diydrones/comments/1ube5sd/simulation_software_recommendation/
- https://www.reddit.com/r/AerospaceEngineering/comments/1t55f9g/thinking_of_using_jsbsim_for_a_productionready/
- https://github.com/benchflow-ai/skillsbench (guide read, Apache-2.0)
- https://github.com/spencerfolk/rotorpy (guide read, MIT)
- https://github.com/Xiaosanti213/PX4-Autopilot-AllInOne (guide read, BSD-3-Clause)

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. A rotor is a `motor` on a site whose `gear` holds its thrust and yaw torque. The loader runs it; `isaac-lab` refuses it by name (`ISAAC_LAB_ACTUATOR`: its actions address joints) and `mjx` refuses a reset that moves the body, so export a hover task as a Gymnasium id.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/drone.xml` · check: `target.json` names the quantity, unit and tolerance, for example the quadrotor hovers within 0.05 m for 10 s · search: "drone", "define the target", "quadrotor"
2. **Write the smallest model** · ops `physics.control` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "drone representation", "drone hover"
3. **First test on trunk** · ops `physics.control` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: thrust balances weight at hover and the attitude loop is stable · search: "first test", "attitude control"
4. **Lay out the parts** · ops `physics.control` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `physics.control` · world `world_branch {world_id, name}` per part: `airframe`, `controller`, `wind` · check: `airframe` writes `src/parts/airframe.xml` (mass, inertia and rotors); `controller` writes `src/parts/controller.py` (attitude and position loops); `wind` writes `src/parts/wind.py` (gusts and drag); each runs alone with trunk's settings and touches nothing else · search: "rotor thrust", "wind gust"
6. **Assemble by merge** · ops `physics.control` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "aerial vehicle"
7. **Sweep on branches** · ops `physics.control` · world `world_branch {world_id, name}` per value of attitude gain (three values around the tuned one), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "attitude gain"
8. **Verify** · ops `env.rollout`, `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "trajectory"
9. **For film, then tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "drone for film", "render cache"
### Assemble by merge
Merge airframe, then controller, then wind: a controller is tuned on the merged airframe before disturbances. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: rotor constants are the airframe branch's; gains the controller branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of attitude gain; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
