---
name: factory-cell-conveyor-and-warehouse
title: Factory cell, conveyor and warehouse
description: Machines that work together on a flow of goods: an arm at a conveyor, a sorting or packing station, a palletising cell, mobile robots carrying totes between racks.
aliases: factory cell, work cell, conveyor belt, pick from a moving belt, palletising cell, bin picking station, warehouse robots, sorting line, automated warehouse, 工厂产线
---

# Factory cell, conveyor and warehouse

Machines that work together on a flow of goods: an arm at a conveyor, a sorting or packing station, a palletising cell, mobile robots carrying totes between racks.

- **Arm at a belt**: cartons arrive on a conveyor, one arm picks and places them.
- **Sorting and packing station**: chutes, diverters, bins and a light gate that times each item.
- **Palletising cell**: an arm stacks cartons in a pattern inside guards.
- **Warehouse floor**: wheeled bases move totes along aisles between racks and stations.
- **Whole line as a flow**: stations, queues and belts where the question is throughput, not contact.

## Sub-kinds

| Sub-kind | What people ask for | Representation | Route today | Parameters that decide it | Verified by |
|---|---|---|---|---|---|
| Arm at a moving belt | pick cartons from a conveyor | one MJCF: arm, belt modelled by hand, cartons as box geoms | upload > physics.control | belt speed, arrival gap, arm cycle time | pick error under 5 mm; no missed carton over 50 arrivals |
| Chute and sorter | cartons slide into the right bin | static chutes, diverter on an actuator, touch sensor as light gate | physics.run | chute angle, friction, diverter timing | exit speed against the friction formula; every carton in its bin |
| Palletising cell | stack a pattern on a pallet | arm, guards, cartons with mass and friction | physics.control | carton mass, friction, layer pattern | a stack of 5 stands for 2 s; no contact with guards |
| Bin picking | pick from a jumbled tote | tote walls, 10 to 40 objects settled by gravity | physics.batch (settle) > physics.control | object count, hull count an object | settles with penetration under 2 mm; pick success over seeds |
| Warehouse floor | bases carry totes along aisles | racks as boxes, wheeled bases on velocity actuators | physics.control or a kinematic script in sandbox.run | aisle width, base speed, number of bases | no rack or base-to-base contact; tasks an hour |
| Line as a flow | throughput over a shift | stations, queues and belts as events, no contact | sandbox.run | arrival rate, service time, buffer size | queue length and throughput against the queueing formula |
| People in the aisles | workers crossing a floor | agents in a room with obstacles | crowd.run | door widths, agent count | no agent inside an obstacle; exit flow |

## Representation

MJCF (read today): every machine in one file, each with a name prefix and a named frame at every station (pick, place, light gate, bin). The engine has no conveyor element, so a belt is modelled by hand: a sliding surface driven by a velocity actuator, or a row of rollers; say which in the model. Cartons and totes are box geoms with mass and friction, not hulls. A whole line as a flow needs no geometry: a table of stations with arrival and service times.

## Engines

`physics.control` (an arm or a base working against the belt, up to 4 cameras a step) · `physics.run` (chutes, stacks, settle tests) · `physics.batch` (many start states of one tote or one arrival) · `physics.measure` (penetration, limits, speed) · `crowd.run` (people on the floor) · `sandbox.run` (the flow model, timing scripts, plots). Cell composition waits for *(proposed)* robot.describe (not available yet).

## Parameters

| Parameter | Typical value | Why |
| --- | --- | --- |
| Belt speed | 0.1 to 0.5 m/s for picking (from memory) | sets the time window of a pick |
| Arrival gap | 1 to 5 s between cartons (from memory) | with cycle time, decides whether the arm keeps up |
| Arm cycle time | 2 to 6 s a pick and place (from memory) | throughput is one over the larger of gap and cycle |
| Carton mass and friction | 0.5 to 20 kg; friction 0.3 to 0.6 on a belt (from memory) | grip force, stack stability, chute speed |
| Aisle width | 1.2 to 3 m (from memory) | whether two bases can pass |
| Simulation step | 1 to 2 ms | many box contacts on a moving surface |

## Define the target first

Which machines and where each station frame is (metres, in one cell frame); what arrives, how often and how heavy; the belt speed; what counts as done for one item (carton in bin B within 2 cm); the number that matters for the cell (cartons an hour, misses in 100, minimum clearance to guards).

## Build it

- **Machines**: upload each robot's MJCF folder; attach them at their mounts with prefixes in a `sandbox.run` script.
- **Fixtures**: frames, guards, chutes and belt bed from `cad.build`; collision shapes from `mesh.collision`, or box geoms where the shape allows.
- **Belt**: model it once, check that a carton on it moves at belt speed, and reuse it.
- **Flow first**: when the question is throughput, write the event model in `sandbox.run` before any contact model.
- **Task scene**: *Scene and task environment* adds the reset distribution and the success predicate.

- **Throughput over a shift:** `line.flow` runs the stations as discrete events (cycle times, servers,
  buffers, belt transport time, breakdowns) and names the bottleneck; the cell's physics stays in `physics.run`.
- **Picking from a moving belt:** the sequencer is a state machine in `sandbox.run` driving a `physics.control`
  session: aim at the carton's position plus belt speed times the reach time, close when within tolerance, and
  score it with `measure.trajectory`.
- **Factory toy:** the belt and sorter recipe in the game-engine skill.

## Verify

Loads with zero warnings · a carton on the belt moves at belt speed within 2 percent · every pick and place frame is inside reach with the rated payload · no contact with guards over the cycle · a stack of 5 cartons stands for 2 s · the light-gate trigger time equals distance over belt speed within one control step · throughput of the contact model agrees with the flow model within 5 percent.

## First test

Written from the formula below; it has not been run on Render Box yet.

**Case.** Carton sliding down a chute.

**Operation.** `physics.run`

**Set-up.** One MJCF: a plane tilted by rotating gravity (gravity = 9.81 x (sin a, 0, -cos a)) with a = 30 degrees, a 5 kg carton as a 0.3 m box with a free joint resting on it, geom friction 0.3 on both, condim 3. Released from rest; 1 s.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"timestep": 0.001, "integrator": "implicitfast", "cone": "elliptic", "friction": "0.3 0.005 0.0001", "steps": 1000, "measures": ["displacement", "penetration"]}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| Acceleration along the chute | 2.356 | m/s^2 | 2 percent | g (sin a - mu cos a) with a 30 degrees, mu 0.3 |
| Distance after 1 s | 1.178 | m | 2 percent | a t^2 / 2 |
| Speed after 1 s | 2.356 | m/s | 2 percent | a t |

Also check: penetration under 2 mm; the carton does not tumble.

## Common failures

A belt that moves but does not carry (friction too low, or the surface speed set on the wrong body) · cartons modelled as hulls where a box geom would do · station frames measured in different frames · a step too long for many box contacts, so stacks creep · throughput quoted from one seed.

## For film

A film route reads the stepped states, as on the other system pages: resample body poses to the film's frame rate, give one visual mesh for each body as GLB named as in the MJCF, in metres with z up. No operation writes this hand-over package today: a script in `sandbox.run` assembles it.

## Benchmarks

- **RoboFactory**: several arms working in one cell, judged by task success under shared constraints (engine: SAPIEN; read from its repository line in the benchmark list, no page here yet).
- **Navigation in aisles**: see `docs/benchmarks/arena-rosnav.md` for a scored traversal task.

## Not available yet

Operations this sheet names that Render Box does not have: robot.describe. There is no conveyor element, no discrete-event operation and no fleet manager; each is a script today.

## Not verified

Speed, gap, cycle, mass and aisle values are conventions from memory; none was re-read. The chute case was not run. No belt model was run on Render Box.

## Sources

- https://mujoco.readthedocs.io/en/stable/modeling.html
- https://github.com/google-deepmind/mujoco_menagerie
- https://github.com/MARS-EAI/RoboFactory

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. A belt is a slide joint under a `joint_velocity` controller. `env/layout.json` holds the hall, and `procthor` writes it as a house; a room type ProcTHOR does not know (a warehouse) is kept and listed in the notes. The form holds no camera, so labelled images come from the render operations, not from the package.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/cell.xml` · check: `target.json` names the quantity, unit and tolerance, for example the cell moves 120 parts an hour with no jam · search: "factory cell", "define the target", "factory cell"
2. **Write the smallest model** · ops `physics.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "factory cell representation", "conveyor"
3. **First test on trunk** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: parts ride the conveyor at its belt speed and none falls off · search: "first test", "warehouse"
4. **Lay out the parts** · ops `physics.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `physics.run` · world `world_branch {world_id, name}` per part: `layout`, `conveyor`, `robots` · check: `layout` writes `src/parts/layout.xml` (floor, fixtures and guards); `conveyor` writes `src/parts/conveyor.xml` (belts and rollers); `robots` writes `src/parts/robots.xml` (pickers and their cycles); each runs alone with trunk's settings and touches nothing else · search: "throughput", "pick and place"
6. **Assemble by merge** · ops `physics.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "jam"
7. **Sweep on branches** · ops `physics.run` · world `world_branch {world_id, name}` per value of belt speed (0.2, 0.3, 0.4 m/s), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "belt speed"
8. **Verify** · ops `line.flow`, `measure.trajectory` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "cycle time"
9. **For film, then tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "factory cell for film", "render cache"
### Assemble by merge
Merge layout, then conveyor, then robots. A MuJoCo model typed `mjcf` in `world.types.json` merges by element: different bodies, geoms and actuators from two branches both land; one attribute changed two ways (a path like `/mujoco/worldbody/body[mug]/@pos`) is a clash. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: belt speed is the conveyor branch's; a robot's cycle time the robots branch's; a station's place is the layout's: `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of belt speed; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
