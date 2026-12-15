---
name: render-box-robot-or-mechanism-model
description: Make a robot or a mechanism as a model that loads and moves: one description file, its meshes, a facts table and a check report. Use it for "give me a UR5e with a gripper", "turn this URDF into MJCF", "model this four-bar". Not for one object's collision and mass, the scene around the robot, moving it to a goal, or whether the design is strong enough.
---

# Robot or mechanism model

Use it when a person needs a robot or a mechanism as a model that loads and moves: "give me a UR5e with a Robotiq gripper", "turn this URDF into MJCF", "make a two-wheel base with these sizes", "model this four-bar". The product is a model folder: one description file, its meshes, a facts file and a check report.

Not for: one object's collision and mass (`render-box-sim-ready-asset-preparation`), the table and objects around the robot (`render-box-scene-and-task-environment`), moving it to a goal (`render-box-scripted-controller-and-trajectory`), or whether the design is strong and fast enough (`render-box-hardware-design-check`).

## What done looks like

- The model **loads with zero warnings** in MuJoCo and steps 5 s under gravity without a NaN.
- **Facts match the source**: joint count, actuated count, total mass within 5 percent, each joint's range, force and speed limit.
- **Every link has mass and a physical inertia** (positive, triangle inequality holds).
- **It holds a pose**: with actuators on, joint drift under 0.01 rad over 5 s.
- **Named hooks exist**: end-effector site, mount site, camera sites, a `home` keyframe.
- **Licence stated** for a fetched model, from its own folder.

## Define the target first

Write down: which robot, or its kinematics (joints, axes, ranges), sizes (m), masses (kg) and actuators (type, force limit, gain); the form wanted (MJCF today; URDF, SDF, USD *(to add)*); the tool at the end; what the model is for (planning needs clean collision, learning needs fast collision, film needs visual meshes). Pick the route: fetch, convert, or build.

Keep the model, the task file, every script and the target sheet as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Fetch** a known robot: a robot fetch operation *(to add)* from the Menagerie and robot_descriptions collections. Today: upload the model folder as inputs.
2. **Convert** a URDF or xacro: a robot convert operation *(to add)* (xacro expands, MuJoCo's compiler reads URDF and saves MJCF, Newton's converters write USD, sdformat writes SDF). It reports what was lost: mimic joints, actuators, loops.
3. **Build** a new one: `cad.build` each part (script in mm; check `size`, `volume`, `solids`), `mesh.collision` each part (`scale` 0.001, `max_hulls` 4 to 16), then `physics.assemble` joins the part meshes with fixed, hinge and slide joints, densities and limits into MJCF and URDF, with each part's mass, centre of mass and inertia integrated from its mesh. Actuators are added to the written MJCF in `sandbox.run`.
4. **Check**: a robot check operation *(to add)* (yourdfpy and urdfdom for structure, Pinocchio for mass and inertia, coal for self-collision pairs). Today: `physics.run` for 5 s with measures `energy`, `limits`, `penetration`, `upright`.
5. **Look**: `model.preview` for a mesh; frames from `physics.run` (up to 16) for the whole model in a pose.
6. **Tune** against a measured motion if one exists: `physics.fit` (`joint_damping`, `armature`, `frictionloss`; up to 16 parameters).

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (loads with zero warnings; total mass within 5 percent of the source; joint drift under 0.01 rad over 5 s) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (step 2500 (5 s at 2 ms); frames 1 and 4) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with robot or mechanism model"}`; `docs_list {q: "what number passes for robot or mechanism model"}`; `docs_list {q: "what should I do first on robot or mechanism model"}`.
**Model toolchain.** `robot.fetch {robot}` copies a pinned open-licence model (no download); `robot.check {model}` lists joints, bodies and actuators and fails self-collision or a hold that blows up; `robot.convert {model, to}` turns MJCF into URDF or back and proves joints, ranges, mass and placement by reading the result back; `measure.mechanism {model, limits, rows}` holds clearances and motor curves over a run.

**Sources.** `world.render.json` · `src/look.md` · `src/robot.xml` · `src/parts/<part>.py` · `assets/<meshes>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `physics.run {model: "src/robot.xml", steps: 2500, measures: ["energy", "limits", "penetration", "upright"], frames: 4}` as saved in the recipe; writes a trace, `report.json` and 4 frames; under a minute on CPU.
**Judge.** At step 2500: `physics.measure` shows 0 limit violations and penetration under 2 mm; joint drift under 0.01 rad; the facts table (joint count, actuated count, mass) equals the source. Look at frames 1 and 4: it stands in the home pose. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 kinematic tree with primitive collision — check: loads with zero warnings; joint count and ranges equal the source · 2 real masses and inertias — check: total mass within 5 percent; every inertia positive · 3 limits and position actuators — check: holds the home keyframe 5 s with drift under 0.01 rad · 4 gripper or tool attached (lookup) — check: three named poses reached within 1 mm at the end-effector site · 5 fitted damping, armature and friction (lookup) — check: the fit's residual is under its tolerance on a held-out motion. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | none: robot.fetch, robot.check, robot.convert | loads with 0 warnings; mass within 5%; holds home pose 5 s with drift < 0.01 rad |
| Dexterous hand | core | none: robot.fetch, robot.check, robot.convert | every joint reaches both limits; coupled joints within 0.02 rad |
| Bimanual and mobile manipulator | core | none: robot.fetch, robot.check, robot.convert | both arms reach a shared point within 1 mm; no prefix clash |
| Wheeled and tracked robot | core | none: robot.fetch, robot.check, robot.convert | drives 2 m straight with heading drift < 2 deg; odometry within 2% |
| Custom mechanism, actuator and home-built robot | core | none: robot.fetch, robot.check, robot.convert | degrees of freedom match design; loop residual < 0.5 mm |
| Humanoid | core | none: robot.fetch, robot.check, robot.convert | stands in keyframe 2 s under position control; mass within 5% |
| Quadruped and legged robot | core | none: robot.fetch, robot.check, robot.convert | stands 2 s; foot contacts = 4 |
| Drone and aerial vehicle | works | none: robot.fetch, robot.check, robot.convert | hover thrust = m g within 2% |
| Road vehicle and driving | works | none: robot.fetch, robot.check, robot.convert | wheelbase, track and mass match the sheet; rolls straight |
| Articulated objects and furniture | works | none: robot.fetch, robot.check, robot.convert | hinge and slide ranges match; door holds closed |
| Cloth, rope and thin shells | works |  | hanging rope sag against the catenary; Mattiasson elastica for a bending strip; triangle-pair intersection count; first frame equals the pattern |
| Soft bodies, elastic solids and soft robots | works |  | Cook's membrane tip displacement; patch test; mesh refinement; reaction forces sum to the applied load |
| Liquids | edge |  | dam-break front against Martin and Moyce and the Ritter bound; volume conservation; hydrostatic pressure at rest |
| Smoke, gas and aerodynamics | edge |  | NACA 0012 polar; cylinder Strouhal number at Re 100; lid-driven cavity centreline against Ghia; three-mesh Richardson estimate |
| Granular material and powders | edge |  | column-collapse run-out against Lube; hopper discharge against Beverloo; angle of repose; energy decay |
| Fracture and destruction | edge |  | centre-cracked plate stress intensity against the handbook formula; notched tension test load curve; Kalthoff-Winkler crack angle; mass conservation of fragments |
| Heat transfer and thermal management | edge |  | transient slab against the Fourier series; NAFEMS T4; natural-convection cavity Nusselt number against de Vahl Davis; energy balance |
| Structures under load | works |  | cantilever tip deflection and first frequency; NAFEMS LE1 and LE10; reactions against loads; mesh refinement |
| Human body and biomechanics | works | none: robot.fetch, robot.check, robot.convert | loads; joint count and mass match the source |

## Add complexity in this order

Template header (`compiler angle="radian" autolimits="true"`, `option timestep="0.002" integrator="implicitfast"`, visual class in group 2 without contact, collision class in group 3) → kinematic tree with primitive collision → real masses and inertias → limits and position actuators → armature, damping, friction → gripper or tool → coupled joints, tendons, closed loops → sensors (`render-box-sensor-simulation`) → identified parameters (`physics.fit`).

## Sub-kinds

Catalogue robot · converted description · robot from CAD parts · composed robot (arm plus gripper plus base) · closed-loop mechanism · variant family (one script, many sizes).

## How it is verified

`physics.run` report (zero warnings, energy bounded, no limit violations at rest) · facts table against the source description · `physics.control` reaches the `home` keyframe and two other named poses within 1 mm at the end-effector site · for a mechanism, the degrees of freedom and loop residual under 0.5 mm.

## Benchmarks that exercise this

- **Articulate-Anything** and **URDFormer**: joint type, axis and origin against a reference: the direct test of a model-writing skill.
- **RoboTwin 2.0 generator**, **RoboCasa**, **LIBERO**: every task assumes a loadable robot with named joints and a gripper; their robots are in Menagerie or robosuite's model set.
- **BuildArena**, **BesiegeField**: a machine composed by a model, scored by what it does in simulation.
- **CADAgentBench**: true-scale geometry checks, the standard our `size` and `volume` checks already follow.
Success checks measure: joint parameters against truth, or a functional number after simulation.

## Toolkits

Only the operations named in the steps exist. The packages below are open-source candidates read about in public work; none is in the worker image unless a step above uses it.

MuJoCo Menagerie, robot_descriptions.py, MuJoCo compiler and mjSpec, xacro, yourdfpy, urdfdom, Pinocchio, SDFormat, urdf-usd-converter and mujoco-usd-converter (Newton), OpenUSD, build123d joints, text-to-cad export, dm_control PyMJCF, obj2mjcf, Phobos (inside Blender).

## Practice from public guides

Read from the guides named in `SOURCES.md` and written in our own words; not yet confirmed by a run here.

- Constraints between two attached children (a dual-arm closed chain) are declared on the parent after both are attached.
- An actuator must name its transmission type explicitly; adding one without it does nothing useful.
- `xpos`, `xquat` and `sensordata` are outputs; change state through `qpos`, `qvel`, `ctrl`, mocap bodies.
- When saving history, copy arrays; otherwise every saved step points at the final state.
- MJCF angles default to degrees; URDF is always radians. State it.
- Tune contact in this order: modelling bugs (initial penetration, hull of a concave mesh, bad inertia, units), `implicitfast`, timestep, elliptic cone and `impratio`, `solref`, `solimp`, `condim` and friction, `noslip` last.

## Not available yet

- Nothing in this skill has been run on Render Box; its numbers are starting values from published work.
- Operations the steps mark *(to add)* do not exist: robot fetch, robot convert, robot describe, robot check. Until they do, follow the "Today" route of each step.

Common failures and their fixes are in `lessons.md`.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `src/robot/model.xml` and `facts.json` · check: the target is written first, for example the arm's reach is 0.85 m and every joint moves through its range; `world_files` lists every path the recipe names · search: "robot model", "robot model"
2. **Description file** · ops `physics.assemble` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: one description file loads · search: "robot description", "MJCF"
3. **Meshes and collision** · ops `mesh.collision` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every link has hulls · search: "collision hulls", "meshes"
4. **Check report** · ops `physics.run`, `model.preview` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the facts table matches the model · search: "facts table", "check report"
5. **Lay out the parts on trunk** · ops `model.preview` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `physics.run`, `model.preview` · world `world_branch {world_id, name}` per part: `links`, `actuators`, `sensors` · check: `links` writes `src/robot/links.xml` (bodies and inertias); `actuators` writes `src/robot/actuators.xml` (motors and limits); `sensors` writes `src/robot/sensors.xml` (sensors and sites); each passes its own check alone · search: "mechanism", "MJCF"
7. **Assemble by merge** · ops `model.preview` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge model"
8. **Branch and compare** · ops `physics.run`, `model.preview` · world `world_branch {world_id, name}` per alternative (two inertias or two hull sets), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "inertia"
9. **Verify** · ops `physics.measure`, `measure.trajectory` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of How it is verified above passes · search: "how it is verified", "verified"
10. **Finish and tag** · ops `model.preview` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "robot model delivery", "preview"
### Assemble by merge
Merge links, then actuators, then sensors. Type the model `mjcf` in `world.types.json`: different bodies, joints and actuators from two branches both land; one attribute changed two ways is a clash. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: a joint limit is the actuators branch's, a mass the links branch's; else `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two inertias or two hull sets) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
