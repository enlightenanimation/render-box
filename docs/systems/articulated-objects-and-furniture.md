---
name: articulated-objects-and-furniture
title: Articulated objects and furniture
description: Passive things with moving parts that a robot or a person operates. They have joints but no motors.
aliases: door and drawer simulation, cabinet with hinges, articulated object, openable furniture, hinge and slider joints, fridge door physics, URDF furniture, PartNet-Mobility style asset, microwave door, 铰接物体
---

# Articulated objects and furniture

Passive things with moving parts that a robot or a person operates. They have joints but no motors.

- **Doors and lids**: one hinge (cabinet door, room door, laptop, oven, toilet lid, box flap).
- **Drawers and sliders**: one prismatic joint (drawer, sliding door, window, tray).
- **Storage furniture**: a cabinet or dresser with several doors and drawers in one frame.
- **Appliances**: fridge, microwave, dishwasher, washing machine: doors plus knobs, buttons, racks.
- **Controls**: knobs, switches, buttons, levers, taps, valves (small travel, detents).
- **Tools and small mechanisms**: scissors, pliers, staplers, clamps, folding chairs.
- **Loaded mechanisms**: self-closing hinges, soft-close dampers, gas struts, latches, lid stays
  with a closed kinematic loop.

Static furniture (a table, a shelf) is the trivial case: one fixed body with good collision.
A powered mechanism is `Custom mechanism and hardware design`.

## Sub-kinds

| Sub-kind | What people ask for | Representation | Route today | Parameters that decide it | Verified by |
|---|---|---|---|---|---|
| Hinged door or lid | cabinet, fridge, laptop, box lid | hinge joint, range, damping, frictionloss | physics.run or physics.control | axis placement, damping, range | pendulum period; stop at the limit |
| Sliding drawer | drawer, sliding door, tray | slide joint with range and frictionloss | physics.run | frictionloss, range, clearance 2 mm | pull force equals frictionloss; no jam over the sweep |
| Latch, catch and spring | self-closing door, click-shut lid | joint spring, equality or contact detent | physics.run | stiffness, springref, detent depth | holds below the release force, opens above it |
| Closed-loop linkage | four-bar, scissor lift, folding frame | tree plus equality connect | physics.run (Kamino in Newton when stable) | equality solref, loop closure | closure error under 1 mm; coupler curve |
| Knob, button and switch | dial, push button, toggle | small hinge or slide with a spring | physics.run or physics.control | travel, spring, actuation force | state changes at the stated force |
| Parametric furniture | table, shelf, cabinet by dimensions | generated geometry with joints | cad.build > mesh.collision > physics.run (scene_synthesizer proposed) | dimensions, panel thickness, joint ranges | limit sweep with no interference |
| Appliance or fixture | oven, dishwasher, sink with tap | several joints, fixed to the room | physics.run (RoboCasa assets proposed) | joint ranges, handle frames | handles reachable; ranges swept |
| Assembly | flat-pack furniture, peg in hole | parts that mate with tight fits | physics.run at 0.0005 s | clearance, friction, contact margin | insertion completes; no penetration over 0.5 mm |

## Representation

| Form | What it holds | Read today |
| --- | --- | --- |
| MJCF | bodies on `hinge` and `slide` joints with `range`, `damping`, `frictionloss`, `stiffness`, `springref`, `armature`; `equality` for loops; sites for handles | yes |
| URDF | links, `revolute` and `prismatic` joints with limits; the form of PartNet-Mobility and most generators | not by `physics.run` directly |
| OpenUSD, UsdPhysics | revolute and prismatic joint schemas; the form of Isaac and Newton assets | no |
| SDFormat | models with joints, for Gazebo | no |
| Generator call | dimensions and a compartment layout that emit geometry and joints together | no *(proposed scene.compose (not available yet))* |

Every articulated object needs, beside the rigid-body facts: joint type, axis and origin in the
parent, range, a resistance (damping, friction loss), a rest behaviour (stays, springs shut,
latches), and a **named handle** (site or geom) a task can refer to.

## Engines

1. **MuJoCo: `physics.run`, `physics.control`.** Generalised coordinates suit trees of hinges and
   slides; ranges, springs and equality constraints are native. The default.
2. **`physics.batch`** to test one object over many start states or pushes.
3. **`physics.fit`** to recover a real door's damping, friction loss and stiffness from a tracked
   clip (`joint_damping`, `joint_frictionloss`, `joint_stiffness` are fit names today).
4. *(proposed)* **Newton's Kamino solver** (BETA by its own README: not to depend on yet) for hard closed loops (lid stays, scissor lifts);
   **Drake** for hydroelastic contact between a gripper and a handle; **SAPIEN** only with an open
   object set.

## Parameters

| Parameter | Typical | Note |
| --- | --- | --- |
| hinge range | 0 to 1.57 rad cabinet door; 0 to 2.0 rad lid; 0 to 3.14 rad bi-fold | |
| slide range | 0 to 0.3-0.5 m drawer (about 0.8 of the depth) | |
| hinge damping | 0.1 to 2 N m s/rad | |
| slide damping | 1 to 20 N s/m | |
| frictionloss | 0.1 to 2 N m (hinge), 1 to 5 N (slide) | makes a door stay where it is left |
| armature | 0.001 to 0.01 kg m2 | steadies light panels |
| panel mass | 2 to 10 kg cabinet door; 15 to 40 kg room door; 1 to 4 kg empty drawer | |
| opening force at the handle | 5 to 30 N | the usual task threshold |
| self-closing spring | 0.5 to 5 N m/rad | `stiffness` with `springref` |
| soft-close damping | 5 to 50 N m s/rad over the last 0.3 rad | needs a position-dependent force |
| latch holding force | 10 to 40 N | |
| panel gap | 2 to 4 mm | less, and collision hulls rub |
| panel thickness | 16 to 20 mm | |
| timestep | 0.002 s; 0.001 s with latches or stiff loops | |

Furniture dimensions worth knowing: table 0.72 to 0.76 m high, kitchen counter 0.9 m, base cabinet
0.6 m deep, wall cabinet 0.3 to 0.35 m deep, handle 0.03 to 0.05 m proud of the panel.

## Define the target first

- **Function**: every joint travels its whole range and stops at its limits.
- **Effort**: the door opens under N newtons at the handle and not under half of N.
- **Rest**: released at any angle it stays (or closes within T seconds, or latches).
- **Clearance**: no part collides with its frame or a neighbour through the whole travel.
- **Task hooks**: handle sites exist and are reachable from the front; an `opened` predicate
  (joint position past a fraction of its range) is defined.
- **Fit to a real one**: tracked motion of the real door matched within a stated RMS.

## Build it

- **By hand or by agent code today**: parts from `cad.build` (frame, panel, drawer box, handle),
  collision by `mesh.collision` for each *moving* part separately (one hull set a body), joints
  written into the MJCF with axis on the hinge edge, then `physics.run` with `measures:
  ["limits","penetration","energy"]`.
- **From an asset set** *(proposed)*: RoboCasa fixtures (CC BY 4.0) or procedural furniture from
  scene_synthesizer or Infinigen Articulated, converted to MJCF.
- **In a scene**: attach the object to the room, keep joint and site names prefixed by the object.
- **From a real one**: `real2sim.reconstruct` for placement, a tracked clip of it opening, then
  `physics.fit` for damping and friction loss.

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. A fitted cabinet is proved by driving each joint with a test `position` actuator and scoring `joint` atoms; a goal of `joint` atoms above zero exports to a RoboVerse bundle as `Open`.

- **Toy or game prototype:** Rapier revolute and prismatic joints with limits and motors, or Godot hinge and slider
  joints (the game-engine skill's recipe).

## Verify

- **Range sweep**: drive each joint through its range with a small force; `limits` shows no
  overshoot, `penetration` stays under 2 mm, nothing else moves.
- **An analytic case**: a door released from horizontal about a horizontal hinge swings as a
  physical pendulum; a spring hinge with damping returns as a damped oscillator with the expected
  time constant.
- **Force test**: a ramped force at the handle; the joint starts moving at the stated threshold.
- **Convergence**: the same at half the timestep.
- **Loop closure** for mechanisms with stays: constraint violation under 1 mm.
- **Real data**: `measure.trajectory` against the tracked clip.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Cabinet door as a physical pendulum, then a damped close.

**Operation.** `physics.run`

**Set-up.** One MJCF: a door, a uniform box 0.4 m wide, 0.6 m tall, 0.02 m thick, mass 2 kg, on a hinge along one long edge. Run A: hinge axis horizontal, door hanging, released 5 degrees from rest, no damping. Run B: hinge axis vertical (no gravity torque), initial speed 1 rad/s, joint damping 0.05 N m s/rad.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"timestep": 0.001, "integrator": "implicitfast", "joint_damping_A": 0.0, "joint_damping_B": 0.05, "joint_range_deg": "-120 120", "steps": 3000, "measures": ["energy", "limits", "speed"]}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| Run A period | 1.036 | s | 0.5 % | T = 2 pi sqrt(I / (m g d)), I = m (w^2 + t^2) / 3 = 0.1069 kg m^2, d = 0.2 m, small angle |
| Run B hinge speed after 2 s | 0.392 | rad/s | 1 % | omega = omega0 exp(-b t / I), b / I = 0.468 1/s |
| Run B angle travelled as t grows | 2.14 | rad | limit: the door must stop at the 120 degree (2.094 rad) joint limit first | omega0 I / b |

Also check: Number: period and decay inside tolerance; Conservation: in run A total energy drifts by less than 0.1 % over 3 s; Convergence: halving the timestep changes the period by less than 0.1 %; the `limits` measure reports the stop at 120 degrees in run B with no overshoot beyond 1 degree.

## Common failures

- The joint axis placed at the panel's centre instead of its hinge edge.
- One collision hull over the whole cabinet, so drawers are welded shut by contact.
- Panels with zero gap that collide at rest and jitter.
- No resistance at all: a door that swings for ever, or drifts open under solver noise.
- Mass taken from a visual mesh's volume (a hollow drawer weighing 30 kg).
- URDF limits in degrees; mimic joints and closed loops dropped by a converter.
- Handles with no name, so a task cannot find them.
- A dataset used without reading its terms (the common articulated set is shipped as
  non-commercial by ManiSkill).

## For film

The exports in `rigid-bodies-and-contact.md` apply: a transform table a link at the film frame rate, and an event log. Articulated objects add two events: a joint reaching its limit (time, joint name, speed at the stop) and a latch or detent engaging; both are read from joint position against its range, not from contacts. Seeds and the rest test are the same.

## Benchmarks

Articulated objects are tested two ways: building the object (joints in the right place) and using it (open, close, assemble).

| Benchmark | Tasks | What its success check measures |
|---|---|---|
| PartNet-Mobility (`partnet-mobility`) | not counted | none; it is the reference set the generators retrieve from and are scored on |
| Articulate-Anything (`articulate-anything`) | not counted | a critic model rates rendered articulation against the input video; success is joint type, axis and origin within thresholds on PartNet-Mobility |
| Real2Code (`real2code`) | not counted | joint axis and position error; eval_utils/joint_eval.py |
| URDFormer (`urdformer`) | not counted | part and joint prediction accuracy against labelled images |
| Infinite Mobility (`infinite-mobility`) | not counted | none |
| Franka Kitchen (`franka-kitchen`) | 7 | each named subtask done when joint/object qpos within 0.3 of goal (BONUS_THRESH) in kitchen_env.py |
| RoboCasa / RoboCasa365 (`robocasa`) | 365 | _check_success per task class using object-utility predicates (robocasa/utils/object_utils.py) and fixture state (is_open) |
| FurnitureBench / FurnitureSim (`furniturebench`) | 8 | relative pose between assembled part pairs within tolerance; phase score counts assembled pairs (furniture/parts/*.py, furniture.py) |
| IKEA Furniture Assembly Environment (`ikea-furniture`) | 80 | all part connection sites welded |
| DexArt (`dexart`) | 4 | joint progress over threshold in each env |
| ARNOLD (`arnold`) | 8 | continuous goal state within tolerance held for 2 s (drawer 50% open, cup 75% filled): tasks/base_task.py and per-task checkers |
| BEHAVIOR-1K (OmniGibson, BEHAVIOR Challenge 2025) (`behavior-1k`) | 1016 | BDDL :goal over object states (inside, ontop, cooked, filled, open, covered...) evaluated every step: OmniGibson/omnigibson/tasks/behavior_task.py with bddl3/bddl/activit |

## Toolkits

Today: MuJoCo, `cad.build`, `mesh.collision`, `physics.fit`. To add, in order: RoboCasa's CC BY
fixtures, scene_synthesizer (parametric cabinets, exports URDF and USD), Infinigen Articulated,
a URDF-to-MJCF step, Newton (Kamino, when it leaves beta) for loops. Refused or held: PartNet-Mobility (terms unread;

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### gaoypeng/3dcodeverse/harness/skills/c3d-urdf-joints/SKILL.md (Apache-2.0)

**Teaches what we lack.**
1. The frame rule: put each link's frame at its pivot; the joint origin is the child's pivot minus the parent's; visual and collision origins are minus the pivot. Keep the pivots in the generating code and print both origins, then copy them.
2. A rest-pose check is not enough: sweep every joint to its lower and upper limit with the others at zero, then 8 seeded random whole-body poses, and test clearance in each. A graze at one limit counts as a failure.
Ours: `cad.build` or MJCF authoring, then `physics.run` rows that place each joint at its limits with the `penetration` and `limits` measures.

**Where it sits in the agent loop.** write source (pivots as data) and judge (the limit sweep).

**Does not transfer.** Its scoring harness and build-gate wording.

## Not available yet

Operations this sheet names that Render Box does not have: scene.compose.

## Not verified

- RoboCasa's fixture count and whether every fixture file carries the CC BY notice.
- Whether scene_synthesizer writes MJCF (its README shows USD and URDF).
- The parameter bands above are engineering rules of thumb, not measurements made here.

## Sources

- https://mujoco.readthedocs.io/en/stable/XMLreference.html
- https://github.com/NVlabs/scene_synthesizer
- https://github.com/princeton-vl/infinigen
- https://github.com/robocasa/robocasa
- https://www.reddit.com/r/robotics/comments/1wqw8ox/i_made_a_tool_that_generates_robotics_simulation/
- https://github.com/gaoypeng/3dcodeverse (guide read, Apache-2.0)

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/scene.xml` · check: `target.json` names the quantity, unit and tolerance, for example a drawer opens 0.3 m under 20 N within 2 percent · search: "articulated objects", "define the target", "drawer"
2. **Write the smallest model** · ops `physics.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "articulated objects representation", "articulated model"
3. **First test on trunk** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the joint moves through its full range with no penetration and the measured force matches by hand · search: "first test", "hinge joint"
4. **Lay out the parts** · ops `physics.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `physics.run` · world `world_branch {world_id, name}` per part: `carcass`, `joints`, `handles` · check: `carcass` writes `src/parts/carcass.xml` (the fixed body and its collision); `joints` writes `src/parts/joints.xml` (hinges and slides with limits and damping); `handles` writes `src/parts/handles.xml` (grasp sites and handles); each runs alone with trunk's settings and touches nothing else · search: "collision mesh", "mesh.collision"
6. **Assemble by merge** · ops `physics.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "kinematic tree"
7. **Sweep on branches** · ops `physics.run` · world `world_branch {world_id, name}` per value of joint damping (0.1, 0.5, 1 N s/m), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "joint damping"
8. **Verify** · ops `measure.trajectory`, `physics.fit` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "joint range"
9. **For film, then tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "articulated objects for film", "render cache"
### Assemble by merge
Merge from the fixed frame out: carcass, then joints, then handles. A MuJoCo model typed `mjcf` in `world.types.json` merges by element: different bodies, geoms and actuators from two branches both land; one attribute changed two ways (a path like `/mujoco/worldbody/body[mug]/@pos`) is a clash. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: a joint limit or damping is the joints branch's; a collision shape is the carcass branch's; anything else, `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of joint damping; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
