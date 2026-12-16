# plan.motion

Render Box operation · `op:plan.motion`

Plans a motion and checks it, NumPy on CPU.

- Source: ops.py (OPS['plan.motion'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: plan.motion, 机器人运动规划步态

## Guidance

Plans a motion and checks it, NumPy on CPU. problem is a render.plan.v1 .json with a method: grid (an area, a resolution, box and circle obstacles and robots [{"id", "start", "goal", "radius", "speed"}]: A* on the grid inflated by the radius, through a flow [vx, vy] as time at speed when given (current- or wind-aware), and prioritised space-time A* for several robots: multi-robot paths with no shared cell or swap); rrt_connect (a kinematic chain, whose joints may carry a URDF-style mimic {joint, ratio, offset} for coupled finger joints or a tendon, sphere and box obstacles, start and goal joint vectors or a goal_site solved by IK, step, resolution, max_iters, shortcut, an optional retime {vel_max, acc_max}: arms, two arms on one base, or a free joint for an SE(3) body); ik (a chain and targets [{"site", "pos", "axis"}] or frames of them solved in turn by damped least squares with a warm start and a scale: one pose, two hands, marker-to-skeleton IK and retargeting a captured motion; workspace_samples reports the reach box and the singular share); min_snap (waypoints, times or speed, mass, thrust_max_total, tilt_max_deg: the seventh-order minimum-snap pieces, checked for thrust and tilt); retime (a joint path, vel_max and acc_max: a shared trapezoid a segment, so joints in one vector stay synchronised); gait (a biped or quadruped from a velocity command or a path: footsteps, footholds on a terrain heightmap within slope_max and step_height_max, Kajita's ZMP preview control of the centre of mass, swing-foot curves, and with a chain and feet_sites the joint targets by IK as out/policy.json, kind pd_targets, for physics.run to track); pattern (a central pattern generator: channels [{"name", "amplitude", "offset", "phase_deg", "min", "max"}] as coupled phase oscillators at frequency_hz that lock to their offsets from a random start, shape sine, square or stance_swing with duty; joint targets, muscle excitations or chamber pressures as out/policy.json; lock_time_s, phase_lock_error_final_deg); excavate (a terrain heightmap, a target level or heightmap and a bucket {width, capacity_m3, depth_max, base, reach_min, reach_max}: greedy passes along the strip with the most material, each at the depth that fills the bucket, never below the target, then the walls slump to repose_deg; bucket-tip path in out/trajectory.json, final ground in out/terrain.npz, remaining volume and overcut checked); frenet (a road vehicle's lattice in its lane's frame: road.lanes as vehicle.run reads them, ego_lane, start {s, d, speed}, target_speed, traffic cars and obstacles; every lane centre by horizon by end speed as quintic and quartic curves, the cheapest one clear of every car and within limits is path and speed for vehicle.run, lane_change and clearance_min_m checked). rrt_connect and ik take constraints [{"kind": coincide | hold | on_circle | on_line}]: both hands on one object, a closed linkage loop, a handle about its hinge or a drawer, each pose projected onto them. A chain is {"base", "joints": [{"name", "parent", "type": revolute | prismatic | free | fixed, "axis", "origin", "rpy", "range", "spheres": [[x, y, z, r]]}], "sites": {name: {"joint", "pos"}}, "self_collision"}, spheres in the child link's frame. Writes out/plan.json, out/trajectory.json (render.trajectory.v1) when the result is timed, and out/metrics.json: pass, and the checks (collision-free at the stated resolution with clearance_min_m, residual_max_m, min_singular_value, velocity and acceleration ratios, thrust_margin, tilt_max_deg, conflicts, constraint_error_max, zmp_error_max_m, zmp_margin_min_m, ik_residual_max_m). An endpoint in collision fails PLAN_ENDPOINT_IN_COLLISION and an unreachable goal_site PLAN_GOAL_UNREACHABLE. Repeats to the bit by seed. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for planning and checking robot motion. Not for mapping a floor: use nav.map.

## Choice

- Best for: planning and checking robot motion
- Not for: mapping a floor
- Instead: `nav.map`
- Costs: cpu on cpu, start 45.0 s, 10.0 s per call (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['plan.motion'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: each test problem (a two-link arm around a sphere, a free body through a slot, a 200 by 200 grid, a ten-waypoint flight) i
- Evidence (limits, row): ops.py OPS['plan.motion'] params and guidance
- Evidence (instead, row): ops.py OPS['nav.map'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row plan.motion: writes out/plan.json
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row plan.motion: its guidance names numpy

## Linked from

- [render-box-mapping-localisation-and-navigation](../skill/render-box-mapping-localisation-and-navigation.md) (`skill:render-box-mapping-localisation-and-navigation`) uses this
- [render-box-motion-planning-and-inverse-kinematics](../skill/render-box-motion-planning-and-inverse-kinematics.md) (`skill:render-box-motion-planning-and-inverse-kinematics`) uses this
- [render-box-scripted-controller-and-trajectory](../skill/render-box-scripted-controller-and-trajectory.md) (`skill:render-box-scripted-controller-and-trajectory`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [RRT-Connect: An Efficient Approach to Single-Query Path Planning](https://doi.org/10.1109/ROBOT.2000.844730) · Reviewed 2026-12-14 · plan.motion's rrt_connect grows two trees and connects them greedily as this paper describes, then shortcuts the path.
  **Limit** · Collision is between spheres and boxes the caller writes; a coarse sphere cover can miss thin parts. Paths are feasible, not optimal, and closed kinematic chains are not handled.
- [Minimum Snap Trajectory Generation and Control for Quadrotors](https://doi.org/10.1109/ICRA.2011.5980409) · Reviewed 2026-12-14 · plan.motion's min_snap builds the seventh-order piecewise polynomial that minimises snap through waypoints, as in this paper.
  **Limit** · Segment times come from the caller or from distance over speed; they are not optimised, and the thrust check is a point-mass bound.
