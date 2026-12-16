---
name: crowds-traffic-and-agents
title: Crowds, traffic and agents
description: Many decision-makers whose simple rules produce a collective pattern. - **Pedestrians**: evacuation, stations, events, counterflow, queues. - **Road traffic**: vehicles on lanes with signals; jams, capacity, signal timing. - **Steering agents for games and robots**: collision avoidance among moving agents (ORCA), navigation meshes.
aliases: crowd simulation, pedestrian flow, evacuation simulation, traffic simulation, boids and flocking, social force model, agent-based model, car following, 人群仿真
---

# Crowds, traffic and agents

Many decision-makers whose simple rules produce a collective pattern. - **Pedestrians**: evacuation, stations, events, counterflow, queues. - **Road traffic**: vehicles on lanes with signals; jams, capacity, signal timing. - **Steering agents for games and robots**: collision avoidance among moving agents (ORCA), navigation meshes. - **Rule-based populations**: epidemics, segregation, markets, flocking, predator-prey. - **Film crowds**: placed figures along tracks (the first grid's use of `crowd.run`).

## Sub-kinds

### Pedestrians in open space

- **Route:** crowd.run.
- **Decides it:** speed mean and sd, radius, dt 0.1 s.
- **Check:** reached_share, collisions over 5 seeds.

### Pedestrians in buildings (walls, doors, stairs)

- **Route:** crowd.run engine jupedsim [proposed].
- **Decides it:** door width in m, journey stages.
- **Check:** bottleneck flow per metre against published ranges.

### Road traffic

- **Route:** traffic.run with SUMO [proposed]; sandbox.run car-following model today.
- **Decides it:** demand in vehicles per hour, time headway, signal plan.
- **Check:** point on the fundamental diagram; jam wave speed.

### Abstract agents on grids or networks

- **Route:** sandbox.run with Mesa; agents.run [proposed].
- **Decides it:** rule parameters, grid size, seeds.
- **Check:** known outcome of the model (segregation index, cycle period).

### Flocks and swarms

- **Route:** sandbox.run boids.
- **Decides it:** neighbour radius, three rule weights.
- **Check:** polarisation order parameter.

### Queues and services

- **Route:** sandbox.run with SimPy.
- **Decides it:** arrival and service rates, servers.
- **Check:** mean wait against the single-server formula.

## Representation

- Pedestrians: walkable area as polygons with holes, exits, waypoints; agents as discs with a desired speed.
  `render.crowd.v1` today holds an area box, circular obstacles and groups with spawn and goal boxes.
- Traffic: SUMO network (`.net.xml`), routes (`.rou.xml`), signals, detectors; OpenStreetMap as a source.
- Agents: a model class, a parameter table, a seed; outputs as per-step tables (CSV, Parquet).
- Tracks: `render.tracks.v1` (position and yaw a sample); JuPedSim SQLite; SUMO floating-car data.

## Engines

1. `crowd.run` (CPU): social-force walkers, up to 20,000 agents, 64 seeded rows; measures collisions, clearance,
   reached and stuck shares; exports tracks.
2. `sandbox.run`: any rule model written by hand in NumPy.
4. Second: ORCA rule, Recast navigation meshes.
5. Refused: FLAME GPU 2 and AgentTorch (AGPL).

## Parameters

| Parameter | Typical value |
| --- | --- |
| Free walking speed | mean 1.34 m/s, sd 0.26 m/s |
| Body radius | 0.2 to 0.25 m |
| Pedestrian time step | 0.01 to 0.1 s |
| Relaxation time (social force) | 0.5 s |
| Jam density | about 5.4 persons/m2; discomfort above 2 to 3 |
| Bottleneck flow | 1.3 to 1.9 persons per second per metre of width |
| Vehicle length + minimum gap | 5 m + 2.5 m |
| Acceleration / comfortable braking | 2.6 / 4.5 m/s2 |
| Driver time headway | 1 to 1.5 s |
| Lane capacity | 1,800 to 2,200 vehicles an hour |
| Replicates for an agent model | 30 seeds or more a setting |

## Define the target first

- an evacuation time with a spread across seeds,
- a flow through a door or a density that must stay below a limit,
- a travel time or queue length at a junction,
- a final state of a rule model (share infected, segregation index) with a confidence interval,
- for film: no overlaps and every agent reaches its goal.

## Build it

- **Open space or hall with pillars**: `crowd.run` with groups and circular obstacles; `count` 16 or more; read
  `out/measures.json`.
- **Rooms, corridors and doors**: not expressible today (obstacles are circles). After JuPedSim: polygons and
  exit stages.
- **Traffic**: after SUMO: `netgenerate` or an imported network, flows, `traci` loop, detector outputs.
- **Rule model**: `sandbox.run` with a seeded NumPy model, one row per parameter setting and seed.
- **Into a film**: `crowd.run` with `export_row` writes tracks for previs and matte.

- **Scripted routes and signals:** `crowd.run` groups take `waypoints` (boxes visited in order) and the crowd
  takes `gates` (circles closed over time windows: a door, a crossing light).
- **Calibrating to counted flow:** start `crowd.run` calls together over speed and spacing variants, measure flow
  at a fixed line from each export in `sandbox.run`, and keep the variant nearest the count.

## Verify

- Conservation: agents created equals agents arrived plus agents present.
- Reference curves: speed against density follows Weidmann's diagram; bottleneck flow per metre in the band
  above; RiMEA test 1 (a 40 m corridor at 1.33 m/s is walked in 26 to 34 s).
- Emergent checks: lanes form in counterflow; arches and clogging appear at narrow doors.
- Traffic: flow-density diagram peaks near capacity; no collisions or teleports logged; queue discharge near
  1,800 vehicles an hour a lane.
- Rule models: SIR final size solves z = 1 - exp(-R0 z); Schelling reaches 70 to 80 percent like neighbours
  from a 30 percent preference; the agent result approaches the mean-field equation as N grows.
- Seeds: report mean and spread, never one run.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** One walker in free space, then two opposing groups in a wide corridor.

**Operation.** `crowd.run`

**Set-up.** Two render.crowd.v1 files. A: area [0,0,30,10], no obstacles, one group of 1, spawn [1,5,1,5], goal [21,5,21,5], speed [1.34, 0], radius 0.25. B: area [0,0,40,10], two groups of 20 walking in opposite directions, speed [1.34, 0.26].

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"crowd": "free_walk.json or counterflow.json", "steps": 400, "dt": 0.1, "stride": 1, "count": 5, "seed": 0}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| A: travel time over 20 m | 14.9 | s | +0 to +10 % (start-up acceleration only adds time) | distance over desired speed, 20/1.34 |
| A: reached_share, collisions | [1.0, 0] |  | exact | nothing to collide with |
| B: reached_share across 5 seeds | 1.0 |  | at least 0.95 each seed; obstacle_penetration_max_m 0 | corridor density 0.1 persons/m2 is free flow in the Weidmann diagram |

Also check: Number: travel time and shares inside tolerance; Shape: speed never exceeds the desired speed by more than 5 %; the same seed repeats to the bit; Convergence: dt 0.05 changes travel time by less than 2 %.

Note: Travel time is read from rows.npz positions, not from speed_mean. The Weidmann free-flow statement is recalled, not re-read.

## Common failures

1. One seed reported as the answer.
2. Agents oscillate or pass through each other because the step is too large for the force stiffness.
3. Everyone has the same speed: no overtaking, unrealistic lanes.
4. Head-on symmetric start: agents deadlock; add small noise.
5. Density measured by counting in a box (noisy); use Voronoi density.
6. Traffic demand above capacity silently dropped (vehicles wait outside the network).
7. A film crowd with repeated looks side by side (`variant_reach` exists for this).

## For film

- **Output a film step reads:** `rows.npz` plus `out/cache/tracks.json` (render.tracks.v1) from `export_row`.
- **Units and axes:** metres, z up, yaw in radians.
- **Time of each saved frame:** sample k is at k x stride x dt seconds.
- **Domain size:** `area` [x0, y0, x1, y1] from the crowd file.
- **Fields worth colouring:** speed, local density (persons/m2). For each, the simulation step writes the global minimum and maximum and the 1 to 99 % range into `film_facts.json` [proposed], with the unit, so the legend is exact.
- **Trajectory export (proposed, one form for all particle systems):** `traj.npz` with `pos` [frame, particle, 3] float32, `t` [frame] seconds, `fps` (fixed), `units`, `box` if periodic, and `unwrapped: true`: positions are unwrapped across periodic boundaries so trails and displacement are right; a wrapped copy is derived, never the reverse.
- **Value image:** beside each colour frame save one float channel from the same camera (EXR, or NPY for 2D frames) holding the raw field value per pixel. Round trip: invert the colour map on the film frame and compare with the value image; pass when the mean error is under 2 % of the fixed range.

## Benchmarks

**Flow / SUMO-RL** (throughput and mean speed on ring, merge and grid networks), **highway-env** (speed, lane, collision reward; parking goal), **SMARTS**, **Nocturne**, **GPUDrive** (goal reached without collision or leaving the road), **Waymax and the Sim Agents challenge** (realism likelihood of simulated agents against logs: the nearest thing to a crowd-realism score), **MetaDrive and ScenarioNet**, **nuPlan** (closed-loop score), **Habitat 3.0 social navigation** and **Arena-Rosnav** (a robot among walking people; success, collisions, time). None checks pedestrian flow itself. Requested: the RiMEA guideline test cases and the JuPedSim validation set (fundamental diagram, bottleneck flow).

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### K-Dense-AI/scientific-agents/scientific-agents/traffic-engineer/skills/traffic-engineer/SKILL.md (MIT)

**Teaches what we lack:** how a traffic run is judged.
- Flow equals density times speed; every result is placed on that diagram first.
- Order of work: plan, data, build, error-check, calibrate, alternatives, report. Calibrate on one representative day and validate on data held back.
- Saturation flow comes from headways measured from the fourth vehicle onward (3600 over headway in seconds).
- Level of service uses different units by facility (delay at junctions, density on motorways); never compare across types.
**Agent loop:** proposed traffic.run (not available yet) (SUMO) then a crowd.measure (not available yet)-style check that the simulated point sits on the fundamental diagram.
**Does not transfer:** United States manuals and commercial tools named there.

### K-Dense-AI/scientific-agent-skills/skills/simpy/SKILL.md (MIT)

**Teaches what we lack:** queues. `crowd.run` moves bodies; it has no service desks, tills or lifts.
- Write the conceptual model first: entities, resources, time unit, stopping event.
- Bound every run by time, events and replications; a time horizon alone does not stop a zero-delay loop.
- One random stream per source of randomness, seeds in a manifest.
- Verify against a closed form (a single-server queue's mean wait) before the real model; build intervals from replications, not from customers within one run.
**Agent loop:** proposed agents.run (not available yet) with a queue kind; today a `sandbox.run` program.
**Does not transfer:** the bundled validation scripts.

### PedestrianDynamics/jupedsim/notebooks (LGPL-3.0 library; notebooks not re-pulled today)

**Teaches what we lack:** walls and routes. `crowd.run` takes only circular obstacles.
- Walkable area is a polygon with holes; exits are polygons; a journey is a list of stages (waypoint, queue, exit) with transitions.
- Standard cases to copy as tests: bottleneck of stated width, corridor, corner, stairs.
- Trajectories write to a small database file at a fixed frame rate.
**Agent loop:** `crowd.run` with engine `jupedsim`, then the film or the measure step.
**Does not transfer:** the notebooks' plotting; the library is LGPL so we link it unmodified.

### PedestrianDynamics/PedPy/notebooks (MIT; notebooks not re-pulled today)

**Teaches what we lack:** measuring a crowd. Our op returns tracks and no numbers.
- Density by counting in an area and by Voronoi cells; speed over a frame window; flow across a line with the count-over-time slope.
- The pairing of density and speed gives the fundamental diagram to hold against published curves.
- Inputs are a trajectory table at a known frame rate plus the walkable polygon.
**Agent loop:** proposed crowd.measure (not available yet) after `crowd.run`.
**Does not transfer:** function names quoted from memory in our sheet need checking against the installed version.

### eclipse-sumo/sumo/docs/web/docs/Tutorials (EPL-2.0 with GPL-2.0-or-later secondary; docs not re-pulled today)

**Teaches what we lack:** the smallest complete traffic run.
- Three files: nodes and edges compiled to a network, a route file with vehicle types and flows, a configuration naming both with begin and end times.
- Control through the step interface: advance one step, read vehicle positions and speeds, change a signal phase.
- Outputs: per-vehicle trace at fixed interval, trip summaries.
**Agent loop:** proposed traffic.run (not available yet); the trace feeds `blender.render` or a page.
**Does not transfer:** map import needs network access; ship small hand-written networks.

## Not available yet

Operations this sheet names that Render Box does not have: agents.run, crowd.measure, traffic.run.

- To add first: JuPedSim (walls, doors, routing; pip wheel), PedPy (density, flow, fundamental diagram), SUMO
   (traffic; pip wheels), Mesa (rule models; pure Python).

## Not verified

- No published timing for JuPedSim or SUMO was read today.
- The Weidmann and RiMEA numbers are recalled values; read the RiMEA guideline before coding a check.
- Whether `crowd.run`'s social-force constants reproduce the fundamental diagram: it has no density measure to
  tell.

## Sources

https://github.com/PedestrianDynamics/jupedsim.
(`python_modules/jupedsim/jupedsim/simulation.py`), https://github.com/PedestrianDynamics/PedPy,
https://github.com/eclipse-sumo/sumo (`tools/traci/main.py`), https://github.com/mesa/mesa (`mesa/model.py`),
https://github.com/snape/RVO2, https://github.com/ncase/polygons.
- https://github.com/K-Dense-AI/scientific-agents (guide read, MIT)
- https://github.com/K-Dense-AI/scientific-agent-skills (guide read, MIT)
- https://github.com/PedestrianDynamics/jupedsim (guide read, LGPL-3.0 library; notebooks not re-pulled today)
- https://github.com/PedestrianDynamics/PedPy (guide read, MIT; notebooks not re-pulled today)
- https://github.com/eclipse-sumo/sumo (guide read, EPL-2.0 with GPL-2.0-or-later secondary; docs not re-pulled today)

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. Traffic is `env/roads.json`: roads, lanes counted from 0 (negative for the opposite direction) and actors, pedestrians among them. `openscenario` writes it as OpenSCENARIO 1.0 and OpenDRIVE 1.4 text; nothing steps it here, and crossing roads are not joined into a junction.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/crowd.json` · check: `target.json` names the quantity, unit and tolerance, for example 200 agents leave the hall within 90 s with no overlap · search: "crowds and traffic", "define the target", "crowd simulation"
2. **Write the smallest model** · ops `crowd.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "crowds and traffic representation", "traffic"
3. **First test on trunk** · ops `crowd.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: agents reach their goals with no overlap and speeds inside the page's band · search: "first test", "agents"
4. **Lay out the parts** · ops `crowd.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `crowd.run` · world `world_branch {world_id, name}` per part: `layout`, `agents`, `events` · check: `layout` writes `src/parts/layout.json` (walls, exits and lanes); `agents` writes `src/parts/agents.json` (groups, speeds and goals); `events` writes `src/parts/events.json` (timed blocks and signals); each runs alone with trunk's settings and touches nothing else · search: "exits", "evacuation"
6. **Assemble by merge** · ops `crowd.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "lanes"
7. **Sweep on branches** · ops `crowd.run` · world `world_branch {world_id, name}` per value of agent desired speed (1.0, 1.3, 1.6 m/s), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "agent desired speed"
8. **Verify** · ops `crowd.flow`, `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "density"
9. **For film, then tag** · ops `blender.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "crowds and traffic for film", "render cache"
### Assemble by merge
Merge layout, then agents, then events; type the JSON files `json` in `world.types.json` so different groups merge by key. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: a group's speed is the agents branch's; an exit both moved is a layout decision on trunk: `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of agent desired speed; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
