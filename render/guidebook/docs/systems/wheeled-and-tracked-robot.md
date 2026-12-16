---
name: wheeled-and-tracked-robot
title: Wheeled and tracked robot
description: A ground robot that moves on wheels or tracks; no arm is needed.
aliases: differential drive robot, rover, mobile robot, tracked vehicle, skid steer, wheeled base, mecanum wheels, robot navigation platform, 轮式机器人
---

# Wheeled and tracked robot

A ground robot that moves on wheels or tracks; no arm is needed.

- **Differential drive**: two driven wheels and a caster (TurtleBot3, Create 3, most hobby bases).
- **Skid steer**: four or six fixed wheels, turns by slipping (Husky, Jackal).
- **Ackermann**: steered front wheels (race cars at 1:10 scale; full cars are *Road vehicle and driving*).
- **Omnidirectional**: mecanum or omni wheels, or powered casters.
- **Tracked**: two belts on sprockets and rollers (rescue and farm robots).
- **Planar abstractions**: a point or unicycle on a 2D map with no contact at all, for navigation logic.

## Sub-kinds

| Sub-kind | What people ask for | Representation | Route today | Parameters that decide it | Verified by |
|---|---|---|---|---|---|
| Differential drive | TurtleBot, hobby two-wheel base | free body, two hinge wheels, ball caster | hand-written MJCF > physics.run or physics.control | wheel radius, wheel separation, caster friction 0 | 0.66 m in 4 s at 5 rad/s with r 0.033 m; spin yaw rate r (wr - wl) / track |
| Skid steer | Husky, Jackal, four fixed wheels | four hinge wheels, left and right driven together | physics.run | lateral friction (turning needs slip), track, wheelbase | turns in place; yaw rate below the no-slip formula by a stated factor |
| Ackermann small car | 1:10 race car | steering hinges with an equality for geometry, rear drive | physics.control | wheelbase, steering limit, tyre friction | turning radius = wheelbase / tan(steer) within 5 percent at low speed |
| Mecanum or omni | holonomic warehouse base | planar joints for manipulation studies; anisotropic friction or small rollers for true wheels | physics.control | roller angle 45 degrees, friction pair | sideways speed matches the mecanum formula within 10 percent |
| Tracked | rescue or farm robot | 6 to 10 wheels a side driven together today; Chrono tracked template proposed | physics.run (multibody.run proposed) | track tension and shoe friction not modelled today | stated as an approximation; slope and step climb only |
| Rough terrain and slopes | ramp, kerb, heightfield | hfield geom or box steps | physics.batch over slope and friction | slope angle, friction, centre of mass height | holds on tan(slope) < friction; tips at the computed angle |
| 2D planar abstraction | navigation logic, fleets | unicycle or point model, no contact | sandbox.run (NumPy) | speed and turn limits, map resolution | path length and time against the planner's own optimum |

## Representation

MJCF (read today): a free body with hinge wheels and velocity actuators; a caster as a frictionless sphere or a ball joint; mecanum rollers as anisotropic friction or many small rollers. URDF and xacro with wheel macros and `ros2_control` tags; SDFormat with Gazebo's diff-drive and tracked-vehicle plugins. Chrono::Vehicle JSON for tracked and wheeled vehicles on soft soil. A YAML world for 2D simulators (IR-SIM).

## Engines

1. `physics.run` and `physics.control`: wheel contact on hard ground, ramps, kerbs, pushing.
2. `physics.batch`: slope, friction and payload sweeps.
3. `sandbox.run`: 2D kinematic navigation (PythonRobotics style) where contact does not matter.
4. *(proposed)* multibody.run (not available yet) (Chrono::Vehicle): true tracks, tyres and deformable soil. MuJoCo has no track or soil model; a track is faked with many wheels.

## Parameters

| Parameter | Typical value | Why |
| --- | --- | --- |
| Wheel radius, track width | 0.033 m and 0.160 m on TurtleBot3 Burger (from memory) | odometry: v = r (wl + wr) / 2, yaw rate = r (wr - wl) / track |
| Top speed | 0.22 m/s Burger, 1 to 2 m/s outdoor bases (from memory) | controller limits |
| Mass | 1 to 50 kg | traction, tip-over |
| Wheel friction | 0.7 to 1.0 on hard floor; caster 0 to 0.05 (not re-read) | turning without scrub |
| Contact dimension | `condim` 3 for wheels; 6 with rolling friction if it must coast to a stop | stopping distance |
| Wheel collision | a cylinder or an ellipsoid, never a mesh | smooth rolling |
| Controller rate | 20 to 50 Hz velocity commands | matches `diff_drive_controller` |
| Lidar | 360 rays at 5 to 10 Hz, range 0.12 to 3.5 m on the Burger's sensor (from memory) | navigation input |

## Define the target first

Drive type; wheel radius and track (m); mass; top speed and acceleration; the ground (flat, slope in degrees, step height, soil); sensors (wheel encoders, IMU, lidar, camera); the success number (drives a 2 m square and returns within 5 cm; climbs a 15 degree ramp without slipping more than 10 percent).

## Build it

- **Known base**: *(proposed)* robot.fetch (not available yet); today a hand-written MJCF (TurtleBot3 ships URDF only, so it needs *(proposed)* robot.convert (not available yet)).
- **New base**: `cad.build` chassis and wheels, *(proposed)* robot.describe (not available yet) with a `drive: differential` block that writes wheels, caster and velocity actuators.
- **Tracked**: approximate with 6 to 10 wheels a side driven together today; *(proposed)* multibody.run (not available yet) for the real thing.
- **Sensors**: wheel `jointpos` sensors and an IMU site today; *(proposed)* sensor.lidar (not available yet) for the scan.

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. Wheels on `velocity` actuators take a `joint_velocity` controller; keep each actuator's `kv` times the time step below the wheel's inertia, or MuJoCo restarts the world and `step` answers `diverged`. A floor plan rides as `env/layout.json` and exports to a ProcTHOR house (`--to procthor`); the `spl` metric scores the path.

## Verify

Drives straight 2 m with heading drift under 2 degrees · spins in place 360 degrees with the centre moving under 3 cm · odometry from wheel angles matches the body pose within 2 percent on hard ground · holds on the target slope · stops from top speed within the stated distance · encoder and IMU sensors named and present in `obs.json`.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Differential drive: straight line and spin in place.

**Operation.** `physics.run`

**Set-up.** One MJCF: a 1 kg chassis on two cylinder wheels (radius 0.033 m, 0.160 m between wheel centres, friction 1.0) with velocity actuators and a frictionless sphere caster. Run A: both wheels 5 rad/s for 4 s. Run B: wheels +2 and -2 rad/s for 4 s.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"timestep": 0.002, "integrator": "implicitfast", "velocity_kv": 1.0, "wheel_armature": 0.001, "steps": 2000, "measures": ["displacement", "speed", "upright"]}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| Run A distance | 0.66 | m | 2 % (start-up ramp) | d = r w t = 0.033 x 5 x 4 |
| Run B yaw | 3.3 | rad | 2 % | yaw rate = r (wr - wl) / track = 0.033 x 4 / 0.160 = 0.825 rad/s |
| Run B centre drift | 0.0 | m | under 0.01 m | pure rotation |

Also check: chassis displacement in run A; yaw from the chassis quaternion in run B; chassis centre displacement in run B.

## Common failures

Mesh wheels (bumpy ride, false odometry) · caster with friction · track width measured to the wrong point · wheel joints with no armature or damping (velocity servo rings) · gains so high the wheels spin free at start · calling a many-wheel fake a tracked vehicle without saying so.

## For film

A film route reads the stepped states. `physics.control` writes `out/obs.json` after each call (time, qpos, qvel, sensor data and contacts). To hand a simulated motion to a film, resample the joint positions to the film's frame rate (24, 25, 30 or 60) and state the simulation step beside it; give one visual mesh for each body as GLB, named as in the MJCF, in metres with z up; give the root pose in world space. No operation writes this hand-over package today: a script in `sandbox.run` assembles it.

## Benchmarks

- **BARN Challenge / Arena-Rosnav** (300 worlds): time-normalised traversal with no collision.
- **Habitat ObjectNav**, **R2R**, **RxR**: stop within a distance of the goal (3 m in R2R); success rate, SPL, nDTW against a reference path.
- **ProcTHOR / AI2-THOR**: navigation tasks through plugins; object state metadata.
- **PARTNR**: propositions (in room, next to) an episode.
What they measure: path length, time, collisions, final position; almost none uses wheel contact physics. A planar-base model is enough for these; true wheel models matter for the *Hardware design check* row, where no benchmark was found.

## Toolkits

TurtleBot3 description, linorobot2, Project Chrono (PyChrono, Chrono::Vehicle), PythonRobotics, IR-SIM, MuJoCo-LiDAR, gnss-ins-sim, ros2_controllers (diff drive), Nav2, gz_ros2_control, xacro, SDFormat.

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### wimblerobotics/ros2-copilot-skills/differential-drive-model/SKILL.md (Apache-2.0)

The standard skeleton of a differential-drive description: `base_footprint` on the ground under `base_link`; two `continuous` wheel joints; a caster as a frictionless ball (simple) or a swivel (realistic). Wheel separation is measured between wheel centres, and that number and the wheel radius must be the same in the model, the drive plugin and the controller file, or the robot turns the wrong amount and odometry drifts. Our *(proposed)* `drive: differential` block should take exactly these two numbers and write all three places.

**Where it sits in the agent loop:** define the target (two numbers), write source, judge (spin-in-place test).

**What does not transfer:** Gazebo plugin XML.

## Not available yet

Operations this sheet names that Render Box does not have: multibody.run, robot.convert, robot.describe, robot.fetch, sensor.lidar.

## Not verified

All TurtleBot3 figures and the friction values are from memory. No Chrono build for the image was tested; PyChrono's wheel availability on the image's Python was not read.

## Sources

YouTube 9sjTrpxtBaE (diff-drive xacro tutorial, transcript read).
- https://github.com/wimblerobotics/ros2-copilot-skills (guide read, Apache-2.0)

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/robot/model.xml` · check: `target.json` names the quantity, unit and tolerance, for example the robot drives a 2 m square and returns within 0.05 m · search: "wheeled robot", "define the target", "wheeled robot"
2. **Write the smallest model** · ops `physics.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "wheeled robot representation", "differential drive"
3. **First test on trunk** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the robot drives straight with equal wheel speeds · search: "first test", "tracked robot"
4. **Lay out the parts** · ops `physics.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `physics.run` · world `world_branch {world_id, name}` per part: `robot`, `terrain`, `controller` · check: `robot` writes `src/robot/model.xml` (chassis and wheels); `terrain` writes `src/parts/terrain.xml` (floor and obstacles); `controller` writes `src/parts/controller.py` (drive and steering); each runs alone with trunk's settings and touches nothing else · search: "odometry", "terrain"
6. **Assemble by merge** · ops `physics.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "skid steer"
7. **Sweep on branches** · ops `physics.run` · world `world_branch {world_id, name}` per value of wheel friction (0.6, 0.9, 1.2), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "wheel friction"
8. **Verify** · ops `physics.control`, `env.rollout` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "navigation"
9. **For film, then tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "wheeled robot for film", "render cache"
### Assemble by merge
Merge robot, then terrain, then controller. A MuJoCo model typed `mjcf` in `world.types.json` merges by element: different bodies, geoms and actuators from two branches both land; one attribute changed two ways (a path like `/mujoco/worldbody/body[mug]/@pos`) is a clash. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: wheel friction is the robot branch's; obstacle placement the terrain branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of wheel friction; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
