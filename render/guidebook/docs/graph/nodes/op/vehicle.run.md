# vehicle.run

Render Box operation · `op:vehicle.run`

Drives one vehicle by its own closed-loop controller and measures it, NumPy on CPU: a car on a road with traffic and signals, a wheeled or tracked robot, a boat in waves and current, or a quadrotor in wind.

- Source: ops.py (OPS['vehicle.run'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: vehicle.run, 车辆动力学行驶模拟

## Guidance

Drives one vehicle by its own closed-loop controller and measures it, NumPy on CPU: a car on a road with traffic and signals, a wheeled or tracked robot, a boat in waves and current, or a quadrotor in wind. vehicle is a render.vehicle.v1 .json: {"schema": "render.vehicle.v1", "system": "road" | "wheeled" | "boat" | "drone", "body": {...}, "controller": {"kind", gains}, "path": [[x, y(, z)]], "loop", "speed", "goal_radius", "road": {"lanes": [{"id", "points", "width"}], "signals": [{"lane", "s", "green", "red", "offset"}]}, "ego_lane", "traffic": [{"lane", "s", "v", "length"}], "environment": {"current", "waves": {"height", "period", "direction"}, "wind", "gust_sd", "terrain"}, "objective": {"measure", "goal": "min" | "max"}}, metres, seconds, z up. Models: road is a dynamic bicycle with Pacejka magic-formula tyres (B, C, E, mu), steering limits, drag and rolling resistance, with traffic by the intelligent driver model that stops at red signals; controllers pure_pursuit or mpc (linear time-varying MPC on the path errors), each keeping the gap to the car or red light ahead. wheeled is differential drive with wheel speed and acceleration limits and a track slip; with environment terrain {kc, kphi, n, c, phi_deg, K, lateral_mu} (default dry sand) it is a tracked vehicle on deformable soil (body mass, iz, contact_length, contact_width): Bekker sinkage and compaction resistance, Janosi-Hanamoto traction at each track's slip, the hull's speed and yaw rate from the implicit force and skid-moment balance, measured as sinkage_m, compaction_resistance_n, traction_limit_n, drawbar_margin, slip_mean, slip_max and immobilised. boat is Fossen's surge-sway-yaw model with added mass, linear and quadratic drag and a uniform current, plus heave and pitch from the displaced volume of a box hull under a regular wave; controllers los (integral line-of-sight, which crabs into a current) or station (needs body sway_max). drone is a rigid X quadrotor with rotor lag, thrust limits, drag and Ornstein-Uhlenbeck gusts under a cascade position and SO(3) attitude controller, following the path at speed or trajectory (plan.motion's out/trajectory.json). Rows (count, up to 64) differ by seed and, with vary (a .json [{"name": "body.mass", "lo", "hi"}], dotted names under body., controller. or environment.), by a Latin hypercube of those values: a design scored under its controller, and report.json names the best row by objective and ranks each name by rank correlation. Measures a row: tracking_rms_m, tracking_max_m, reached, time_to_goal_s, speed_mean, energy, saturation_share; road adds lat_accel_max, slip_angle_max_deg, off_lane_share, collisions, min_gap_m, red_light_violations, lap_time_s; boat adds heave_rms_m, pitch_max_deg, draft_m against draft_expected_m, station_radius_m; drone adds tilt_max_deg, thrust_margin_min, hover_share. export_row writes out/cache/tracks.json (render.tracks.v1: the vehicle and each car) for previs. Writes out/rows.npz (state [row, sample, x y z roll pitch yaw speed], reference, traffic, values), out/measures.json and out/report.json. Repeats to the bit. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for cars, robots, boats or drones by their own controller. Not for soft-soil traction: use terrain.track.

## Choice

- Best for: cars, robots, boats or drones by their own controller
- Not for: soft-soil traction
- Instead: `terrain.track`
- Costs: cpu on cpu, start 45.0 s, 10.0 s per call (estimate)
- Limits: Rows (count, up to 64) differ by seed and, with vary (a; wall 1800 s
- Evidence (best_for, row): ops.py OPS['vehicle.run'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: a car lap of 6,000 steps in 0.4 s with pure pursuit and 5 s with the MPC, a boat or a drone of 3,000 steps in about 0.3 s,
- Evidence (limits, row): ops.py OPS['vehicle.run'] params and guidance
- Evidence (instead, row): ops.py OPS['terrain.track'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row vehicle.run: writes out/measures.json
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row vehicle.run: its guidance names numpy

## Linked from

- [render-box-demonstration-generation](../skill/render-box-demonstration-generation.md) (`skill:render-box-demonstration-generation`) uses this
- [render-box-game-or-toy-physics-prototype](../skill/render-box-game-or-toy-physics-prototype.md) (`skill:render-box-game-or-toy-physics-prototype`) uses this
- [render-box-mapping-localisation-and-navigation](../skill/render-box-mapping-localisation-and-navigation.md) (`skill:render-box-mapping-localisation-and-navigation`) uses this
- [render-box-motion-planning-and-inverse-kinematics](../skill/render-box-motion-planning-and-inverse-kinematics.md) (`skill:render-box-motion-planning-and-inverse-kinematics`) uses this
- [render-box-parameter-sweep-robustness-and-design-optimisation](../skill/render-box-parameter-sweep-robustness-and-design-optimisation.md) (`skill:render-box-parameter-sweep-robustness-and-design-optimisation`) uses this
- [render-box-reinforcement-learning-policy](../skill/render-box-reinforcement-learning-policy.md) (`skill:render-box-reinforcement-learning-policy`) uses this
- [render-box-scene-and-task-environment](../skill/render-box-scene-and-task-environment.md) (`skill:render-box-scene-and-task-environment`) uses this
- [render-box-scripted-controller-and-trajectory](../skill/render-box-scripted-controller-and-trajectory.md) (`skill:render-box-scripted-controller-and-trajectory`) uses this
- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this
- [Road vehicle and driving](../system/road-vehicle-and-driving.md) (`system:road-vehicle-and-driving`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Congested Traffic States in Empirical Observations and Microscopic Simulations](https://arxiv.org/abs/cond-mat/0002177) · Reviewed 2026-12-14 · vehicle.run's traffic follows the intelligent driver model of this paper, with its parameter names (v0, T, a, b, s0, delta).
  **Limit** · The car model is a single-track bicycle with a lateral magic-formula curve only: no load transfer, combined slip or longitudinal tyre curve. Traffic is one lane-following law with no lane changes.
- [Geometric Tracking Control of a Quadrotor UAV on SE(3)](https://arxiv.org/abs/1003.2005) · Reviewed 2026-12-14 · vehicle.run's drone attitude law uses this paper's error on SO(3) with a position loop and feedforward acceleration.
  **Limit** · The drone is a rigid body with first-order rotor lag and linear drag: no blade-element aerodynamics, ground effect or battery sag.
