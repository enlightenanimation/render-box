---
name: custom-mechanism-actuator-and-home-built-robot
title: Custom mechanism, actuator and home-built robot
description: A machine a person is designing, not a catalogue robot: the simulation answers "will it move, hold and fit".
aliases: custom mechanism and hardware design, linkage design, gear train, four-bar linkage, cam and follower, mechanism simulation, robot hardware design, custom gripper design, CAD to simulation, 机构设计
---

# Custom mechanism, actuator and home-built robot

A machine a person is designing, not a catalogue robot: the simulation answers "will it move, hold and fit".

- **Linkages**: four-bar, slider-crank, scissor lift, pantograph, Stewart and delta platforms (closed loops).
- **Transmissions**: gears, belts, lead screws, cable and tendon drives, differentials.
- **Actuated joints to size**: a hinge or slide with a load, to pick a motor and ratio.
- **Compliant and sprung parts**: latches, detents, suspensions, series-elastic joints.
- **Enclosures and fixtures**: clearance, tip-over and drop questions with no joints at all.

## Sub-kinds

| Sub-kind | What people ask for | Representation | Route today | Parameters that decide it | Verified by |
|---|---|---|---|---|---|
| Planar linkage | four-bar, slider-crank, scissor | tree plus equality connect | cad.build > mesh.collision > hand-written MJCF > physics.run | link lengths, Grashof condition, loop solref | stroke = 2 r for a slider-crank; loop residual under 0.5 mm |
| Geared joint | servo with gearbox, belt reduction | joint with armature = rotor inertia x ratio squared; or joint equality with a ratio | physics.run | ratio 5 to 100, efficiency, frictionloss | output speed = input / ratio; holding torque against m g r |
| Tendon and cable drive | finger tendon, winch, pulley | spatial tendon with pulleys, motor on the tendon | physics.run | tendon length range, moment arm | load rises by drum radius x angle |
| Lead screw and linear axis | printer axis, lift | slide joint with position actuator; screw friction as frictionloss | physics.run | lead, efficiency, self-locking | holds load with motor off if self-locking is claimed |
| Sprung and compliant joint | suspension, latch, series-elastic | joint stiffness and springref, damping | physics.run; physics.fit from a measured motion | stiffness N m/rad, damping ratio | natural frequency sqrt(k / I) within 2 percent |
| Parallel platform | delta, Stewart | several chains closed by equalities | physics.run | leg lengths, joint limits, loop tolerance | platform pose against inverse kinematics within 0.5 mm |
| Enclosure or product with no joints | tip-over, slide and drop questions | free body from cad.build and mesh.collision | physics.batch over tilt and height | centre of mass, footprint, friction | tips at atan(half width / centre of mass height) |
| Home-built robot from parts | printed arm or rover with catalogue hardware | build123d script with bd_warehouse parts (proposed in image) | cad.build > mesh.collision (robot.describe proposed) | density a material, fastener and bearing sizes | mass budget within 5 percent of the bill of materials |

## Representation

| Form | What it holds | Read today |
| --- | --- | --- |
| build123d script | parts in mm, optional joints between parts | `cad.build` builds the solids; its row has no assembly, joint or mass output |
| STEP, STL | geometry only | written by `cad.build`; STL read by `mesh.collision` |
| MJCF | loops by `equality` (`connect`, `weld`, `joint`), gears by `tendon` `fixed` or joint equality with a ratio, springs by `stiffness` and `springref` | yes |
| URDF | trees only: no closed loop, no tendon, no spring | no |
| Onshape or SolidWorks assembly | mates that exporters turn into joints | no (needs an account or Windows) |
| FMU | a mechanism as a co-simulation block | no |

## Engines

1. `cad.build` then `mesh.collision` then `physics.run`: parts, hulls, motion under load.
2. `sandbox.run`: planar linkage kinematics, torque and speed arithmetic, motor curves (NumPy; SciPy through a bash entry's `/opt/tools/venv`; SymPy is not listed).
3. `physics.fit`: recover friction, damping or stiffness from a measured motion (up to 16 parameters).
4. *(proposed)* mech.linkage (not available yet) (pylinkage) for linkage synthesis; *(proposed)* multibody.run (not available yet) (Chrono) for gears with backlash, belts and bushings.

## Parameters

| Parameter | Typical value | Why |
| --- | --- | --- |
| Units | build123d in mm; MuJoCo in m and kg | `mesh.collision` `scale` 0.001 |
| Density | PLA 1240, ABS 1050, aluminium 2700, steel 7850 kg/m3 | mass and inertia from volume |
| Gear ratio and efficiency | 5:1 to 100:1; 70 to 95 percent a stage (rule of thumb) | motor sizing |
| Reflected inertia | rotor inertia x ratio squared, set as `armature` | dominant at high ratios |
| Joint friction | `frictionloss` 0.01 to 0.5 N m; `damping` 0.01 to 1 N m s/rad (hobby scale, not re-read) | holding and settling |
| Loop tolerance | `equality` residual under 0.5 mm | whether the loop is really closed |
| Torque margin | peak under 80 percent of stall or rated; continuous under 30 to 50 percent of stall (rule of thumb) | motor survives |
| Clearance | 0.2 to 0.5 mm printed fits; minimum moving distance over 1 mm | parts do not rub |

## Define the target first

What must move, through what range (degrees or mm), in what time (s), against what load (N or kg at a radius); the actuator candidates (stall torque, no-load speed); the envelope it must fit; what failure means (stalls, collides, tips, overshoots).

## Build it

- **Parts**: `cad.build` one script a part or one compound; check `size` and `volume` with its tolerances.
- **Joints and mass**: *(proposed)* robot.describe (not available yet) reads build123d joints, applies density, writes MJCF with loops as `equality`. Today: write the MJCF by hand around `mesh.collision`'s `collision.xml` and set mass yourself (its row gives one free body and no mass).
- **Motion under load**: `physics.run` with position or motor actuators; measures `limits`, `energy`, `contacts`, `speed`.
- **Sizing**: `sandbox.run` computes required torque and speed from the run's rows against a motor curve.
- **Report**: *(proposed)* mech.check (not available yet) gathers range, torque margin, clearance and tip-over into one verdict.

## Verify

Mass within 5 percent of volume x density · degrees of freedom match the design (a four-bar has 1) · loop residual under 0.5 mm through the whole range · range of motion reached with no unexpected contact · peak and RMS torque with margin against the chosen motor · a textbook case first: a four-bar's coupler curve or a pendulum period within 1 percent.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Slider-crank closed by an equality constraint.

**Operation.** `physics.run`

**Set-up.** One MJCF: crank 0.030 m on a hinge driven at 2 rad/s by a velocity actuator, connecting rod 0.100 m hinged to the crank, a slider on a slide joint along x, rod end joined to the slider by `equality connect`. No gravity. 4 s (more than one turn).

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"timestep": 0.001, "integrator": "implicitfast", "gravity": "0 0 0", "equality": "connect", "steps": 4000, "measures": ["limits", "energy", "speed"]}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| Slider stroke | 0.06 | m | 0.5 % | stroke = 2 r |
| Slider position at crank 90 degrees | 0.09539 | m | 0.5 mm | x = r cos(theta) + sqrt(l^2 - r^2 sin^2(theta)) |
| Loop residual | 0.0 | m | under 0.0005 m throughout | closed loop |

Also check: slider maximum minus minimum over a full turn; slider position when the crank angle passes pi/2; distance between the rod end and the slider pin every step.

## Common failures

Mesh in mm stepped as metres (a 1000-fold error) · a loop closed with a stiff spring instead of a constraint · over-constrained loops that lock or jitter · ratio applied to torque but not to inertia · exporting a looped mechanism to URDF and losing the loop silently · judging a printed part's strength from a rigid-body run (that is *Structures under load*).

## For film

A film route reads the stepped states. `physics.control` writes `out/obs.json` after each call (time, qpos, qvel, sensor data and contacts). To hand a simulated motion to a film, resample the joint positions to the film's frame rate (24, 25, 30 or 60) and state the simulation step beside it; give one visual mesh for each body as GLB, named as in the MJCF, in metres with z up; give the root pose in world space. No operation writes this hand-over package today: a script in `sandbox.run` assembles it.

## Benchmarks

- **BuildArena** (9 tasks): a built machine is scored by simulated transport distance, supported load or lift height.
- **BesiegeField**: simulated distance or throw range of a composed machine.
- **CADAgentBench** (200): a rule-based verifier grades true-scale geometry and unseen load checks.
- **CAD-Recode, Text2CAD, CADBench**: Chamfer distance, IoU, invalid ratio, or model-rated views: geometry only, no motion.
- **Articulate-Anything, URDFormer**: joint type, axis and origin against a reference.
What they measure: either shape fidelity or one functional number from a simulation. `cad.build` with `measure.mesh_match` covers the first kind today; the second needs joints and mass (robot.describe (not available yet) [proposed]).

## Toolkits

build123d (joints and assemblies), bd_warehouse (gears, bearings, fasteners), CadQuery (watch), text-to-cad export and validators, MuJoCo closed loops and tendons, pylinkage, PyDy and SymPy mechanics, Project Chrono, onshape-to-robot (watch; needs an account), Phobos, FMPy and PythonFMU, trimesh, CoACD.

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### pzfreo/build123d-mcp/src/build123d_mcp/skills/b123d-modeling/SKILL.md (Apache-2.0)

A working order for `cad.build` scripts that our mechanism sheet lacked.
- Do not model while reading the request: first write a parameter block (all dimensions in mm, each with its source), no magic numbers inline.
- Choose the body family (plate, turned part, casting, open frame) before detailing; fix a wrong dominant form before adding fillets.
- Build incrementally and keep the last verified checkpoint; verify numerically (bounding box, volume) and only then by picture. These map to `cad.build`'s `size`, `volume`, `solids` checks and its `preview.png`.
- A printed dimension is a real dimension; never replace it with one measured from pixels. If views disagree, ask.
- Heavy features (threads, gears, many fillets) go last and may be simplified.

**Where it sits in the agent loop:** define the target (parameter block), write source, judge (numbers before pictures), add complexity (details last).

**What does not transfer:** Its session server and drawing tools.

## Not available yet

Operations this sheet names that Render Box does not have: mech.check, mech.linkage, multibody.run, robot.describe.

## Not verified

Efficiency, friction and margin rows are rules of thumb. SymPy in the interpreter. build123d's joint export was read in its source but never run. No mechanism was simulated.

## Sources

Reddit threads on four-bar loops in URDF and MJCF and YouTube 1wxIfK3ocXo (motor sizing), kGish1q_WC8 (CAD to MuJoCo) in the evidence records.
- https://github.com/pzfreo/build123d-mcp (guide read, Apache-2.0)

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. A cart-pole is a `torque` controller with a `cos` reward on the pole's hinge; it exports to `gymnasium`, `dm-control`, `mjx` and `isaac-lab`.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/mechanism.xml` · check: `target.json` names the quantity, unit and tolerance, for example the linkage lifts 2 kg at 0.1 m/s with the motor under its rated torque · search: "custom mechanism", "define the target", "home-built robot"
2. **Write the smallest model** · ops `physics.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "custom mechanism representation", "linkage"
3. **First test on trunk** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every joint moves through its range and the actuator never saturates · search: "first test", "actuator"
4. **Lay out the parts** · ops `physics.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `physics.run` · world `world_branch {world_id, name}` per part: `frame`, `drive`, `load` · check: `frame` writes `src/parts/frame.xml` (links from CAD); `drive` writes `src/parts/drive.xml` (motors, gears and transmissions); `load` writes `src/parts/load.xml` (payload and contact); each runs alone with trunk's settings and touches nothing else · search: "gear ratio", "cad.build"
6. **Assemble by merge** · ops `physics.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "torque limit"
7. **Sweep on branches** · ops `physics.run` · world `world_branch {world_id, name}` per value of gear ratio (three ratios the motor can drive), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "gear ratio"
8. **Verify** · ops `physics.fit`, `measure.mesh_match` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "motor"
9. **For film, then tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "custom mechanism for film", "render cache"
### Assemble by merge
Merge frame, then drive, then load. A MuJoCo model typed `mjcf` in `world.types.json` merges by element: different bodies, geoms and actuators from two branches both land; one attribute changed two ways (a path like `/mujoco/worldbody/body[mug]/@pos`) is a clash. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: a link's mass is the frame branch's; gear ratio and torque limits the drive branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of gear ratio; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
