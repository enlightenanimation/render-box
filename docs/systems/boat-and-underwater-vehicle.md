---
name: boat-and-underwater-vehicle
title: Boat and underwater vehicle
description: - **Autonomous underwater vehicle** (torpedo shape, REMUS class): propeller, rudder, stern planes. - **Remotely operated vehicle** (box frame, BlueROV class): four to eight thrusters, hovers, may   carry an arm and a tether. - **Small surface craft** (twin-thruster catamaran, Otter class): three degrees of freedom.
aliases: ship simulation, buoyancy simulation, underwater robot, ROV, AUV, hull in waves, surface vessel, submarine dynamics, added mass, 水下机器人
---

# Boat and underwater vehicle

- **Autonomous underwater vehicle** (torpedo shape, REMUS class): propeller, rudder, stern planes. - **Remotely operated vehicle** (box frame, BlueROV class): four to eight thrusters, hovers, may   carry an arm and a tether. - **Small surface craft** (twin-thruster catamaran, Otter class): three degrees of freedom. - **Ship**: slow, large, described by manoeuvring models (Nomoto, MMG). - **Floating structure** (buoy, platform, wave-energy device): wave response and moorings. - **Glider and sailboat**: buoyancy engine or wind propulsion. - The water itself (waves as a fluid, splashes) belongs to `Liquids`.

## Sub-kinds

| Sub-kind | Examples | What defines it | Parameters that decide it | Verify by | Toolkits |
|---|---|---|---|---|---|
| Torpedo-shaped AUV | REMUS 100 class: 1.6 m, 0.19 m diameter | propeller and fins; needs forward speed to steer | added mass, quadratic drag, fin time constant 0.1 s | depth and heading error, cross-track | Python Vehicle Simulator (MIT) |
| Hovering ROV | observation class 5 to 20 kg up to work class | 4 to 8 thrusters, slightly buoyant | thruster allocation rank; buoyancy above gravity centre; tether drag | station keeping error | MuJoCo body with fluid forces; Fossen-style model |
| Small surface vehicle | Otter class, 2 m, two propellers | differential thrust; planar 3 degrees of freedom | added mass, yaw damping, wind and current | path following error | Python Vehicle Simulator (otter model) |
| Displacement ship | frigate 100 m, tanker, supply vessel 76 m | rudder steered; slow yaw (Nomoto time constants of tens of seconds) | Nomoto gain and time constant, rudder rate limit | turning circle, zig-zag overshoot | Python Vehicle Simulator; MSS |
| Dynamically positioned vessel | supply ship, semisubmersible 84.5 m | tunnel thrusters and main propellers | thrust allocation, wave-frequency filtering | position error in wind and current | Python Vehicle Simulator (supply, semisub) |
| Sailboat and glider | wind or buoyancy driven | sail or wing polars; buoyancy engine | apparent wind; glide angle | velocity made good; depth saw-tooth | thin: script by hand |

## Representation

- Fossen's vector model: pose eta in the earth frame, velocity nu in the body frame, with mass and
  added-mass matrices, Coriolis terms, linear and quadratic damping, restoring forces, actuators.
- Three-degree-of-freedom manoeuvring models: Nomoto K and T, MMG hull, propeller and rudder terms.
- Hydrodynamic coefficients from a hull mesh by a boundary-element solver (Capytaine): added mass,
  radiation damping, wave excitation by frequency.
- Simulator worlds: Gazebo SDF with buoyancy and hydrodynamics plugins; a Stonefish scenario XML.
- MJCF with the medium's density and viscosity set.

## Engines

1. **`physics.run` / `physics.control`** (today): MuJoCo's fluid model gives drag and added mass on
   ellipsoid-approximated geoms when the option density and viscosity are set. There is no free
   surface, no wave, and no buoyancy from displaced volume: buoyancy must be faked with gravity
   compensation. Fair for a neutrally buoyant ROV; wrong for a boat.
2. **`sandbox.run`** (today): Fossen's equations are plain NumPy; a script can integrate them.
3. Not there yet: the Python Vehicle Simulator (ready models and autopilots), ShipMMG, Capytaine,
   Gazebo with hydrodynamics plugins and VRX waves, Stonefish as a separate program.

## Parameters

| Parameter | Typical value |
| --- | --- |
| Water density | 1,026 kg/m^3 sea, 1,000 fresh |
| Kinematic viscosity | 1e-6 m^2/s |
| REMUS 100 length, diameter | 1.6 m, 0.19 m (about 31 kg) |
| Centre of gravity below centre of buoyancy | 0.02 m (sets roll and pitch stiffness) |
| Net buoyancy | neutral to +1 % for an AUV; ROVs slightly positive |
| Added mass | small in surge (about 5 to 10 % of mass for a slender hull), near the displaced mass in sway and heave; half the displaced mass for a sphere |
| Drag | quadratic; coefficient 0.1 to 0.3 on frontal area for a streamlined hull, 0.8 to 1.2 for a box frame |
| Propeller limit and lag | 1,525 rpm, time constant 1.0 s (REMUS model) |
| Fin limit and lag | about 20 degrees; time constant 0.1 s |
| Thruster (ROV) | 30 to 50 N each, dead band near zero, lag 0.1 to 0.2 s |
| Sample time | 0.02 to 0.05 s small vehicles; 0.1 to 1 s ships |
| Current | 0 to 0.5 m/s constant in the earth frame |
| Ship Nomoto K, T | 0.05 to 0.5 1/s, 10 to 100 s |
| Rudder limit and rate (ships) | 35 degrees, at least 2.3 degrees/s |
| Waves | significant height and peak period from a spectrum (JONSWAP); sea state 3 is about 1 m, 6 to 8 s |

## Define the target first

Examples: "hold 10 m depth within 0.2 m and a heading within 3 degrees in a 0.3 m/s cross current";
"follow a lawnmower survey with cross-track error under 1 m"; "station-keep within 1 m radius in
sea state 3"; "turning circle and 10/10 zigzag reported and inside the published range for the
hull". Name the vehicle parameters, the current and the wave state.

## Build it

- **AUV autopilot**: decoupled loops. Speed by propeller; heading by rudder (PID with reference
  model); depth by an outer loop that commands pitch and an inner pitch loop on the stern planes.
- **Path following**: line-of-sight guidance with a look-ahead distance of 2 to 5 vehicle lengths,
  with an integral term for current.
- **ROV**: thrust allocation (pseudo-inverse of the thruster matrix), then six PID loops or a
  model-based controller.
- **Ship**: Nomoto fit from a zigzag, heading autopilot, then MMG for larger motions.
- **Floating body**: Capytaine coefficients, then a time-domain integration with the wave force.

## Verify

- **Conservation**: at rest and neutrally buoyant, nothing moves; with thrust off, speed decays to
  zero and energy only falls.
- **Analytic case**: terminal speed where thrust equals drag; sinking speed of a dense sphere;
  roll period from the metacentric height; a heaving cylinder's natural period.
- **Convergence**: half the sample time; depth and heading traces overlay within 2 %.
- **Real data**: published turning-circle and zigzag results for benchmark hulls (KVLCC2, KCS);
  the REMUS 100 coefficient papers; sea-trial logs.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Terminal speed and neutral buoyancy of a torpedo body.

**Operation.** `sandbox.run`

**Set-up.** A SciPy script for one-axis surge, (m + added mass) dv/dt = T − ½ ρ Cd A v|v|, and a vertical force balance.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"rho_kg_m3": 1026, "diameter_m": 0.19, "length_m": 1.6, "Cd_assumed": 0.2, "thrust_N": 9.0, "mass_kg": 31.9, "added_mass_kg": "about 1 (assumed)", "rtol": 1e-08}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| terminal speed | 1.759 | m/s | 0.5 % | v = sqrt(2T / (ρ Cd A)), A = π(0.095)² = 0.02835 m² |
| buoyancy of a full cylinder of that size | 456.6 | N | arithmetic | ρ g V, V = 0.04536 m³ |
| mass for neutral buoyancy of that cylinder | 46.54 | kg | arithmetic | ρ V |

Also check: Number: terminal speed inside tolerance; Shape: speed rises monotonically and reaches 99 % of terminal without overshoot; Convergence: tighter rtol (1e-10) changes the result by less than 1e-6.

Note: Cd 0.2 and added mass are assumptions for the test, not REMUS data; the real vehicle is not a full cylinder, so its mass is lower than the neutral cylinder mass.

## Common failures

- Forgetting added mass: the vehicle accelerates far too fast sideways.
- Buoyancy applied at the centre of mass: no righting moment, or a vehicle that never rolls back.
- Linear drag only: wrong top speed.
- Current added to velocity after the hydrodynamics instead of using relative velocity.
- Depth controlled by fins at zero speed, where fins do nothing.
- A boat simulated without waves or wind judged for station keeping.
- Euler integration with a large step on stiff restoring forces.

## For film

A film route reads the stepped states. `physics.control` writes `out/obs.json` after each call (time, qpos, qvel, sensor data and contacts). To hand a simulated motion to a film, resample the joint positions to the film's frame rate (24, 25, 30 or 60) and state the simulation step beside it; give one visual mesh for each body as GLB, named as in the MJCF, in metres with z up; give the root pose in world space. No operation writes this hand-over package today: a script in `sandbox.run` assembles it.

## Benchmarks

- **MarineGym** (MIT, Isaac Sim: engine gated): station keeping and tracking rewards for underwater and surface vehicles.
- **HoloOcean** (licence unread; Unreal: gated): scenario files, no built-in score.
- **OceanSim** (no licence detected): sensor simulation, no score.
The catalogue holds no marine benchmark we could run. The nearest usable checks are textbook: turning circle and zig-zag manoeuvres from ship trials, and the terminal-speed test under First test.

## Toolkits

Today: MuJoCo's fluid model; NumPy. To add: Python Vehicle Simulator, ShipMMG, Capytaine, CasADi
for marine MPC; later Gazebo with VRX and hydrodynamics plugins; Stonefish only as a separate
program (GPL-3.0). Refused: HoloOcean (Unreal Engine), OceanSim (Isaac Sim), WEC-Sim (MATLAB).

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### asermas/claude-engineering-skills (MIT)

**What it teaches.** Rules for underwater vehicle numbers. Drag is ½ρv²·Cd·A: always say whether A is frontal or wetted area. Static stability comes from the separation of buoyancy and gravity centres, buoyancy above. Trim slightly buoyant so the vehicle settles when thrust stops. Six thrusters do not guarantee control of six degrees of freedom: check the allocation matrix rank. Never present predicted numbers as measured.
**Mapping.** The boat sheet's parameters and the first test (which names its area). **Loop position:** define, verify.
**Does not transfer.** Hull collapse and seal design.

### MP-AI-20/mechanical-engineering-skills (MIT)

**What it teaches.** Classes for sub-kinds. ROV classes from observation (5 to 20 kg) to heavy work (500 to 3,000 kg); torpedo vehicles from 1.6 m (REMUS 100 class, 8 to 10 h) to 5.4 m. Pressure rises 0.1006 MPa per metre of sea water; design at 1.5 times operating pressure.
**Mapping.** Sub-kind sheets for the boat column. **Loop position:** define.
**Does not transfer.** Hull thickness formulas.

## Not verified

Nothing was run. HoloOcean's repository could not be reached through the API, so its licence text
was not read. Added-mass and drag ranges are textbook values. MuJoCo's ellipsoid fluid model was
not compared with a Fossen model for the same hull.

## Sources

- https://github.com/cybergalactic/PythonVehicleSimulator (`vehicles/remus100.py`, `lib/gnc.py`)
- https://github.com/cybergalactic/MSS · https://github.com/ShipMMG/shipmmg
- https://github.com/capytaine/capytaine · https://github.com/osrf/vrx
- https://github.com/patrykcieslak/stonefish
- https://mujoco.readthedocs.io/en/stable/computation/fluid.html
- https://www.reddit.com/r/ROS/comments/1v0d0qs/auv_simulator_suggestion/
- https://github.com/asermas/claude-engineering-skills (guide read, MIT)
- https://github.com/MP-AI-20/mechanical-engineering-skills (guide read, MIT)

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/vehicle.xml` · check: `target.json` names the quantity, unit and tolerance, for example the hull floats at its design draught within 5 mm · search: "boat or underwater vehicle", "define the target", "buoyancy"
2. **Write the smallest model** · ops `physics.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "boat or underwater vehicle representation", "underwater vehicle"
3. **First test on trunk** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: buoyancy equals weight at rest; drag slows a free glide as by hand · search: "first test", "hull drag"
4. **Lay out the parts** · ops `physics.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `physics.run` · world `world_branch {world_id, name}` per part: `hull`, `thrusters`, `water` · check: `hull` writes `src/parts/hull.xml` (mass, inertia and buoyancy volume); `thrusters` writes `src/parts/thrusters.xml` (thrusters and control surfaces); `water` writes `src/parts/water.py` (current and wave forcing); each runs alone with trunk's settings and touches nothing else · search: "thruster", "added mass"
6. **Assemble by merge** · ops `physics.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "waves"
7. **Sweep on branches** · ops `physics.run` · world `world_branch {world_id, name}` per value of drag coefficient (three values around the page's typical), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "drag coefficient"
8. **Verify** · ops `physics.control`, `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "station keeping"
9. **For film, then tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "boat or underwater vehicle for film", "render cache"
### Assemble by merge
Merge hull, then thrusters, then water. A MuJoCo model typed `mjcf` in `world.types.json` merges by element: different bodies, geoms and actuators from two branches both land; one attribute changed two ways (a path like `/mujoco/worldbody/body[mug]/@pos`) is a clash. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: added mass and drag coefficients are the hull branch's; thrust curves the thrusters branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of drag coefficient; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
