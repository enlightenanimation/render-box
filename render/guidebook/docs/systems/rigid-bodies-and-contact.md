---
name: rigid-bodies-and-contact
title: Rigid bodies and contact
description: Solid objects that do not deform, moving freely and touching each other and the ground. It is the medium under almost every robot scene, and a subject of its own:
aliases: rigid body simulation, falling objects, stacking boxes, collision and friction, bouncing ball, domino run, object pile, contact dynamics, MuJoCo rigid bodies, 刚体仿真
---

# Rigid bodies and contact

Solid objects that do not deform, moving freely and touching each other and the ground. It is the medium under almost every robot scene, and a subject of its own:

- **A few bodies studied closely**: a block on a ramp, a ball bouncing, a top, dominoes, a tool
  dropped on a table. The question is a force, a time or a threshold.
- **Stacks and structures**: towers, arches, shelves of boxes. The question is whether it stands.
- **Piles and clutter**: tens to hundreds of household objects in a bin or on a table.
- **Impacts**: drops, collisions, a hammer blow. The question is a peak force or a rebound.
- **Game-style bodies**: no physical units, tuned to look and feel right, must replay exactly.
- **Loose bodies around a robot**: the objects a gripper pushes and lifts (the robot columns own the
  robot; this sheet owns the objects and the contact).

More than a few thousand grains is `Granular material and powders`. A body that bends is
`Soft bodies and elastic solids`. A body that breaks is `Fracture and destruction`.

## Sub-kinds

| Sub-kind | What people ask for | Representation | Route today | Parameters that decide it | Verified by |
|---|---|---|---|---|---|
| Single body on a surface | slide, tip, roll, bounce | one free body, primitive geoms | physics.run > physics.measure | friction, restitution through solref, timestep | closed form (slip angle, fall time) |
| Stack and tower | will it stand, how does it fall | 2 to 50 boxes, mass ratio under 100 | physics.run; physics.batch for start-state noise | friction, solref time constant, noslip_iterations | weight on the ground; rest test |
| Pile, bin and clutter | objects dropped into a container | 50 to 2,000 convex bodies | mesh.collision > physics.run or physics.batch | contact buffer sizes, timestep 0.001 to 0.002 s | penetration under 2 mm; settles |
| Chain reaction | dominoes, marble run, Newton's cradle | many bodies, timing matters | physics.run with stride to film frames | spacing, friction, restitution | wave speed along the dominoes; energy |
| Impact and throw | projectile, drop test, collision | few bodies, high speed | physics.run at a small step | timestep (motion a step under half the body), margin | range and flight time; momentum |
| Rolling and spinning | wheels, balls, tops, coins | sphere or cylinder geoms, condim 4 or 6 | physics.run | rolling and torsional friction | rolling without slipping: v = omega r |
| 2D toy bodies | pegs, pinball, platform physics | 2D shapes | sandbox.run with Rapier 2D (pymunk proposed) | fixed tick, sub-steps | identical bake twice |
| Contact patch study | grip, pressure, soft pads | compliant surfaces | none today (Drake hydroelastic proposed) | hydroelastic modulus, resolution hint | patch area against Hertz |

## Representation

| Form | What it holds | Read today |
| --- | --- | --- |
| MJCF `.xml` | body tree, geoms (primitive, mesh, height field, SDF plugin), density or mass and inertia, contact pairs, solver options | yes: every `physics.*` op |
| URDF | links with inertial, visual and collision elements | not by `physics.run` (MuJoCo itself compiles URDF; the op takes MJCF only) |
| SDFormat `.sdf` | a world of models with surfaces (friction, bounce), lights, sensors | no |
| OpenUSD with UsdPhysics | rigid body, collider, mass and material schemas | no |
| Meshes `.obj .stl .glb` | visual shape; collision needs convex pieces | `mesh.collision` turns one mesh into MuJoCo-safe hulls |
| Engine code | bodies and colliders created by calls (Rapier, Jolt, Godot, pymunk) | `sandbox.run`, `web.capture` |

A rigid body needs five facts: shape for collision, mass, centre of mass, inertia tensor, surface
(friction, and restitution where the engine has it). Scanned object sets give shape only: mass and
friction must be set from the material.

## Engines

1. **MuJoCo, on CPU: `physics.run`.** One to 256 worlds, float64, soft convex contact. The default.
2. **MuJoCo Warp, on GPU: `physics.batch`.** Up to 65,536 worlds for sweeps and fall tests; the
   same model for every world, start states differ.
3. **MuJoCo step by step: `physics.control`.** When something acts on what it sees.
4. **Rapier, Jolt, Godot, in `sandbox.run`** (and a page through `web.capture`): game-style
   bodies. Repeatable, not claimed accurate (the skill says so).
5. *(proposed)* **Drake** for pressure-field (hydroelastic) contact and a convex solver with large
   steps; **Project Chrono** for hard non-smooth contact, gears and granular beds; **pymunk** for
   2D in Python; **Newton** to couple rigid bodies with cloth, cables or sand.

What MuJoCo does not do: exact hard impacts with a restitution coefficient (its contact is soft and
has no bounce parameter; bounce comes from `solref`), contact patches with pressure, guaranteed
no-penetration, and more than a few hundred bodies in a pile at speed.

## Parameters

| Parameter | Typical | Note |
| --- | --- | --- |
| timestep | 0.002 s (MuJoCo default); 0.0005 to 0.001 s for small or stiff parts; 1/60 s with 4 to 8 sub-steps in game engines | the first thing to halve |
| sliding friction | 0.5 to 1.0; rubber on wood about 1; steel on steel about 0.6; PTFE about 0.05 | MuJoCo takes the larger of the two geoms' values |
| condim | 3 sliding; 4 adds torsional; 6 adds rolling | a ball never stops rolling at 3 |
| torsional, rolling friction | 0.005 m, 0.0001 m (MuJoCo defaults, lengths) | |
| solref (time constant, damping ratio) | 0.02 s, 1 | time constant at least twice the timestep; smaller is stiffer |
| solimp | 0.9, 0.95, 0.001 | |
| density | 1000 kg/m3 default; softwood 500, ABS 1050, glass 2500, aluminium 2700, steel 7850 | scanned sets carry none |
| contact margin | 0 to 0.002 m | |
| integrator | Euler; implicitfast for damped models; RK4 only without contact | |
| restitution (game engines, Chrono) | 0 to 0.8 | MuJoCo has none |
| collision pieces a mesh | 8 to 32 convex hulls | |
| bodies in one world | up to about 200 in MuJoCo before buffers and speed bind | raise `nconmax`, `njmax` or `buffer_margin` |

## Define the target first

State what must be measurably true before modelling anything:

- a **threshold** (slips above 31 degrees; topples above 0.4 m/s push),
- a **time or distance** (comes to rest within 1.5 s, 0.8 m from the start),
- a **force** (peak contact force under 50 N),
- a **count** (all 40 objects inside the bin, none through the floor),
- **stability** (the stack stands 10 s; kinetic energy under 1e-3 J),
- **replay** (the same inputs give the same final state to the bit).

Then choose the tolerance and the engine. If the target is a peak impact force or a rebound height,
MuJoCo's soft contact is the wrong instrument: say so.

## Build it

- **Single study**: write the MJCF by hand, primitives first. `physics.run` with
  `measures: ["energy","penetration","contacts","speed"]` and `frames` for a look.
- **Scene**: object models from a set, poses sampled without overlap, one `physics.run` to settle,
  the settled state saved as the keyframe.
- **Sweep**: rows of start states in `physics.batch` today; parameter rows need one model file a
  value through `physics.run` items until per-row parameters exist *(proposed)*.
- **Stress**: rising drop height or push speed as rows; read `report.json` stability by row.
- **Toy**: Rapier or Godot in `sandbox.run`, baked once, drawn by frame number.
- **Mesh in**: `mesh.collision` first; never collide a raw concave mesh.

- **Toy or game prototype:** bake Rapier (2D or 3D) in `sandbox.run` and write `render.tracks.v1` from the bake
  (the game-engine skill's recipe) so a film or Foley pass reads the same motion.

## Verify

- **Conservation**: without actuation or damping, energy drift under 1 percent a second
  (`energy` measure). Momentum of a free pair before and after a collision.
- **An analytic case**: block on an incline slips at tan(theta) = mu; a pendulum's period is
  2 pi sqrt(L/g); a sliding block stops in v squared over 2 mu g.
- **Convergence**: the answer at half the timestep within tolerance (`physics.fit` already applies
  this as `dt_half_m`).
- **Contact quality**: peak penetration under 2 mm, no `PHYSICS_OVERFLOW`, no unstable rows.
- **A second engine** *(proposed)* for any number that depends on the contact model.
- **Real data**: a filmed drop tracked to `render.tracks.v1`, compared with `measure.trajectory`.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Block on an incline: slip threshold and sliding distance.

**Operation.** `physics.run`

**Set-up.** One MJCF: a plane tilted by rotating gravity (gravity = 9.81 x (sin a, 0, -cos a)), a 1 kg box 0.1 m cube with a free joint resting on it, geom friction 0.5 on both, condim 3, elliptic cone. Rows: one start state a model; two models, a = 20 degrees and a = 35 degrees.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"timestep": 0.001, "integrator": "implicitfast", "cone": "elliptic", "friction": "0.5 0.005 0.0001", "solref": "0.004 1", "noslip_iterations": 3, "steps": 1000, "measures": ["displacement", "penetration", "energy"]}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| displacement after 1 s at 20 degrees (tan 20 = 0.364 < 0.5: holds) | 0.0 | m | under 0.002 m (soft contact creeps without noslip) | static friction, tan(a) < mu |
| displacement after 1 s at 35 degrees | 0.805 | m | 2 % | s = 0.5 g (sin a - mu cos a) t^2 = 0.5 x 9.81 x (0.5736 - 0.4096) x 1 |
| normal force at 35 degrees | 8.04 | N | 1 % | m g cos a |

Also check: Number: the three values inside tolerance; Conservation: at 35 degrees, kinetic energy gained plus friction work (mu N s = 3.24 J) equals potential energy lost (m g s sin a = 4.53 J) within 2 %; Convergence: halving the timestep to 0.0005 s changes the sliding distance by less than 0.5 %; penetration stays under 1 mm.

## Common failures

- Objects spawned overlapping, which explode on the first step.
- Millimetre meshes read as metres (a 50 mm cube weighing 125 tonnes).
- Thin walls and fast bodies tunnelling; small light parts jittering at 2 ms.
- Inertia from a non-watertight mesh; mass given with a density also present.
- A pile that overflows contact buffers.
- Treating a repeatable game-engine result as accurate.
- Reading bounce from MuJoCo as if it had a restitution coefficient.

## For film

Today `physics.run` returns `rows.npz` (qpos, qvel a kept step); the three exports below are proposed additions to it, and until they exist `sandbox.run` derives them from the rows.

1. **Transform table.** One row a body a film frame: scene object name, position in metres, quaternion (w x y z), z up, at the film's frame rate. Choose `stride` so kept steps land on frames: stride = 1 / (fps x timestep), e.g. timestep 1/480 s and stride 20 for 24 fps; pick a timestep that divides the frame time exactly.
2. **Contact event log** beside the cache: time, position, both geom names and their material names, normal impulse or relative normal speed at first touch, and for sliding and rolling a start time, end time and tangential speed. An event starts when a pair's contact appears and ends when it has been absent for two steps. `foley.events` is the consumer.
3. **A contact on a chosen frame.** Run once, read the event time t0, then shift the start: delay the release by (t_target - t0) for a falling body, or solve the launch speed for a thrown one, and re-run; it converges in one or two passes because free flight is closed-form. For many events, fit start times with `physics.fit` against target times.
4. **Fixed seeds.** Every random draw (start poses, spawn order) comes from a stated seed; `physics.run` on CPU repeats exactly, `physics.batch` repeats exactly only with full determinism on (6.7 times slower by the op's guidance), so film caches come from CPU runs.
5. **Rest test.** A body is at rest when linear speed is under 1 mm/s and angular speed under 0.01 rad/s for 0.25 s; after that, hold its transform constant in the table so a settled pile does not shimmer. Report the rest time a body.
6. **Loops.** For an emitter loop, make the emit period equal the loop length and run two periods, keeping the second; bodies must leave the frame or come to rest within one period. A seamless loop of a settling pile does not exist: cut on rest instead.

## Benchmarks

Rigid contact is tested as pushing, stacking, building and predicting outcomes.

| Benchmark | Tasks | What its success check measures |
|---|---|---|
| PHYRE (`phyre`) | 50 | two target bodies touching for 3 s |
| Physion / Physion++ (`physion`) | 8 | accuracy vs ground truth and human judgements |
| Gymnasium classic control and Box2D (CartPole, Pendulum, BipedalWalker, LunarLander, CarRacing) (`gymnasium-classic-box2d`) | 10 | return thresholds in the registration (reward_threshold) and termination rules in each env file |
| Push-T (`pusht`) | 1 | coverage of goal T area > 95% |
| Ravens / CLIPort tasks (`ravens`) | 10 | goal list of object-pose matches / zone coverage with partial credit (ravens/tasks/task.py reward) |
| RGB-Stacking (`rgb-stacking`) | 5 | stack height / contact criteria in task.py |
| OCRTOC (`ocrtoc`) | not counted | mean object pose distance to target layout |
| BuildArena (`buildarena`) | 9 | simulated transport distance, supported load or lift height; analyze/sim_*.py |
| BesiegeField (compositional machine design) (`besiegefield`) | not counted | simulated distance / throw range |
| StableText2Brick (BrickGPT) (`stabletext2lego`) | not counted | validity + physical stability rate |
| LLMPhy / TraySim (`llmphy`) | 100 | accuracy of predicted final stable/toppled states |
| SimBench (ChronoBench) (`simbench-chrono`) | not counted | a rule-based judge model calibrated to experts; chronobench/judge.py |
| PhySimCode (`physimcode`) | 160600 | re-run the code and compare with the input video |

## Toolkits

Today: MuJoCo, MuJoCo Warp, Rapier, Jolt, Godot, `mesh.collision`. To add, in order: Google Scanned
Objects as MJCF (object set), pymunk, Drake, Project Chrono, SymPy mechanics (analytic cases),
Newton. Refused with their open alternative: Isaac Sim, Isaac Gym, RaiSim, CoppeliaSim, MotrixSim
.

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### MuJoCo modelling guide and Drake hydroelastic guide (Apache-2.0; BSD-3-Clause)

**Teaches what we lack.**
Two contact models, their own knobs:
- MuJoCo: `solref` (time constant, damping ratio) and `solimp` (impedance curve) make contact soft by design; keep the time constant at or above two timesteps, prefer elliptic cones and `implicitfast`, add `noslip_iterations` only when slip under load matters.
- Drake hydroelastic: each body gets a hydroelastic modulus (or is rigid), a resolution hint for its pressure-field mesh and a dissipation value; contact is a patch with area, not points. Softer modulus and coarser hint are faster and less exact.
A study that depends on friction or a contact patch should state which model produced it.

**Where it sits in the agent loop.** look up (what the knobs mean) and judge (which contact model the number depends on).

**Does not transfer.** Drake is not in the image: it stays a proposed second engine.

### PyPI name check (harvest pkg) (facts)

**Teaches what we lack.**
Two package names are traps: `pychrono` on PyPI is an unrelated timing library (Project Chrono's Python comes from conda), and `rapier` on PyPI is an unrelated OpenAPI tool. Current versions seen: mujoco-warp 4.1.0, mjlab 1.6.1, newton 1.9.0, scene-synthesizer 1.15.0, optuna 5.1.0, SALib 1.6.0, cma 4.6.0, rtamt 0.4.10.

**Where it sits in the agent loop.** look up (the package the name really installs).

**Does not transfer.** -

## Not verified

- Whether `import mujoco` works inside `sandbox.run` (its guidance does not list it; the skill names
  mink, gymnasium and robosuite as image components).
- Every speed figure except those quoted from a README in the records.
- The typical values above come from MuJoCo's documented defaults and common material tables, not
  from a run here.

## Sources

- https://mujoco.readthedocs.io/en/stable/modeling.html
- https://www.youtube.com/watch?v=aI6xvUNAeq0 (rolling friction needs condim 6)
- https://www.youtube.com/watch?v=HL1-yIvwSHI (contact models and stiffness)
- https://www.reddit.com/r/godot/comments/1vjig1h/rapier_vs_godot_vs_box2d3d_vs_jolt/
- https://github.com/kevinzakka/mujoco_scanned_objects

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. A push task scores by `in` on a box site (the goal zone) joined with `static`; `roboverse` takes `in` and not `static`, and `mjx` refuses a reset that moves a body.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/scene.xml` · check: `target.json` names the quantity, unit and tolerance, for example the stack stands 10 s with kinetic energy under 1e-3 J · search: "rigid bodies", "define the target", "rigid body"
2. **Write the smallest model** · ops `physics.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "rigid bodies representation", "contact"
3. **First test on trunk** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: energy, penetration and contacts read sane on the first run · search: "first test", "friction"
4. **Lay out the parts** · ops `physics.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `physics.run` · world `world_branch {world_id, name}` per part: `ground`, `objects`, `pushes` · check: `ground` writes `src/parts/ground.xml` (floor and fixed bodies); `objects` writes `src/parts/objects.xml` (the bodies and their hulls); `pushes` writes `src/parts/pushes.json` (start states and pushes); each runs alone with trunk's settings and touches nothing else · search: "stacking", "timestep"
6. **Assemble by merge** · ops `physics.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "mesh.collision"
7. **Sweep on branches** · ops `physics.run` · world `world_branch {world_id, name}` per value of timestep (0.002, 0.001, 0.0005 s), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "timestep"
8. **Verify** · ops `physics.measure`, `measure.trajectory` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "settle"
9. **For film, then tag** · ops `foley.events`, `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "rigid bodies for film", "render cache"
### Assemble by merge
Merge ground, then objects, then pushes: settle before disturbing. A MuJoCo model typed `mjcf` in `world.types.json` merges by element: different bodies, geoms and actuators from two branches both land; one attribute changed two ways (a path like `/mujoco/worldbody/body[mug]/@pos`) is a clash. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: timestep and solver are trunk's (halve the timestep first); a body's density the objects branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of timestep; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
