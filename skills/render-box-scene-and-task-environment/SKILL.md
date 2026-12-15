---
name: render-box-scene-and-task-environment
description: Build a place and a job in it for a robot or controller: a table of objects to sort, a kitchen drawer to open, a bin of parts, a corridor to cross, with a scene that loads and settles and a task with reset, success test and time limit. Use it for "a tabletop sorting environment", "a room for this mobile robot". Not for the robot model itself, one object's collision and mass, or a scene rebuilt from film.
---

# Scene and task environment

Use it when a person asks for a place and a job in it: a table with objects to sort, a kitchen with
a drawer to open, a bin of parts, a corridor to cross, a room for a robot to work in. The product is
a scene that loads and settles, plus a task: how it resets, what counts as success, how long it runs.

Not for: the robot model itself (*Robot or mechanism model*), one object's collision and mass
(*Sim-ready asset preparation*), a scene rebuilt from film (`render-box-real-to-sim-reconstruction-and-scene-capture`), a
benchmark folder with a hidden verifier (`render-box-benchmark-task-with-verifier`, which packages what this
skill makes), or a picture of a room with no physics.

## What done looks like

- The scene **loads with zero warnings** and **settles**: after 1 to 3 s simulated, kinetic energy
  under 1e-3 J, peak penetration under 2 mm, no body below the floor.
- **Every object is separate** and has mass, inertia, friction and collision pieces.
- **Named hooks**: cameras, object bodies, handle and goal sites.
- **A reset distribution** with a seed: N resets give N valid, different, settled scenes
  (report the share rejected).
- **A success predicate** written against names (object centre inside the goal box; drawer joint
  past 80 percent of its range) and proved both ways: false at reset, true after a scripted solve.
- **A time limit** in steps and the control rate.
- Units, the up axis and the licences of every asset, in a manifest.

## Define the target first

Write one paragraph: who acts (which robot, or none), on what, to reach which state, seen by which
sensors, and how much the scene must vary (fixed, randomised poses, randomised objects, randomised
room). Then choose the scale, which decides the route:

| Scale | Bodies | Route |
| --- | --- | --- |
| Table-top | 1 to 20 objects | hand-composed MJCF |
| Work cell or kitchen | fixtures with joints, 10 to 50 objects | fixture set plus object set |
| Room or house | rooms, doors, furniture, clutter | staged generation, coarse to fine |

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Collect parts.** Robot model (another row's product), fixtures, objects. New parts: `cad.build`, then `mesh.collision` for each moving part. Check each with `model.preview`.
2. **Compose** with `physics.compose`: a scene file of fixtures from its library (table, shelf, bin, conveyor with a driven belt, pallet rack, pallet, guard panel, and articulated cabinet, drawer unit, door and lidded box with joint limits), loose objects on named support surfaces, cameras and an optional robot file. It writes one MJCF with floor and lights, every object a body with a free joint, names prefixed by instance. Fixtures outside its library: `cad.build` and a `sandbox.run` edit of the written MJCF.
3. **Place**: the same call draws `resets` seeded poses that do not overlap on their surface within `clearance`, writes them to `resets.json` and as keyframes, and reports the valid share; a zero-step contact check on `physics.run` catches what footprints miss.
4. **Settle** with `physics.run`, `measures: ["energy","penetration","speed"]`, 500 to 1,500 steps; keep the final state as the keyframe. Unstable rows are rejected samples, not results.
5. **Look**: `frames` on that call from the named cameras.
6. **Write the task**: reset ranges, the success predicate, the time limit, the observation list.
7. **Prove the predicate**: false at reset; true after a scripted solve through `physics.control` (or by setting the goal state directly and stepping zero times).
8. **Vary**: `physics.batch` over N seeded resets to measure the valid share.
9. **Hand over**: a world with model, assets, task file and manifest; `render-box-robotics-export` packages it as a task folder.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (everything rests within 2 s; zero penetration over 2 mm; the success predicate is false at reset and true on the scripted solution) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (step 1000; frames 1 and 4) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with scene and task environment"}`; `docs_list {q: "what number passes for scene and task environment"}`; `docs_list {q: "what should I do first on scene and task environment"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/scene.xml` · `src/task.json` (predicate, reset ranges) · `src/parts/<part>.py` · `assets/<object meshes>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `physics.run {model: "src/scene.xml", steps: 1000, measures: ["penetration", "energy", "speed"], frames: 4}` as saved in the recipe; writes a trace, `report.json` and 4 frames; under a minute.
**Judge.** At step 1000: `physics.measure` shows penetration under 2 mm and every body under 1 cm/s; all objects inside the workspace box. Frames 1 and 4: nothing floats, nothing is inside the table. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 table and primitive objects — check: settles in 2 s; penetration under 2 mm · 2 real objects with collision hulls — check: each rests stable; none falls through or jitters · 3 robot placed and the predicate written — check: predicate false at reset, true on a scripted solution · 4 reset sampler (lookup) — check: 20 of 20 seeds settle and are reachable · 5 cameras and variants (lookup) — check: the target is in view in frame 1 of every camera. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no scene composer or object and fixture library a scene-composition operation (not built) | settles (kinetic energy under 1e-3 J, penetration under 2 mm); predicate false at reset and true after a scripted solve; share of valid resets |
| Dexterous hand | core | no scene composer or object and fixture library a scene-composition operation (not built); many small contacts need a 0.5 to 1 ms step; no tactile patch model | settles (kinetic energy under 1e-3 J, penetration under 2 mm); predicate false at reset and true after a scripted solve; share of valid resets |
| Bimanual and mobile manipulator | core | no scene composer or object and fixture library a scene-composition operation (not built) | settles (kinetic energy under 1e-3 J, penetration under 2 mm); predicate false at reset and true after a scripted solve; share of valid resets |
| Rigid bodies and contact | core | no scene composer or object and fixture library a scene-composition operation (not built) | settles (kinetic energy under 1e-3 J, penetration under 2 mm); predicate false at reset and true after a scripted solve; share of valid resets |
| Articulated objects and furniture | core | no scene composer or object and fixture library a scene-composition operation (not built); no articulated-object source; no URDF input | settles (kinetic energy under 1e-3 J, penetration under 2 mm); predicate false at reset and true after a scripted solve; share of valid resets |
| Wheeled and tracked robot | works | `physics.compose` places fixtures and a `terrain` height field (rough, steps, slope, stairs); `vehicle.run` with `environment.terrain` adds soft ground (Bekker sinkage, track slip) | settles (kinetic energy under 1e-3 J, penetration under 2 mm); predicate false at reset and true after a scripted solve; share of valid resets |
| Humanoid | works | no scene composer or object and fixture library a scene-composition operation (not built); no policy in the loop on GPU | settles (kinetic energy under 1e-3 J, penetration under 2 mm); predicate false at reset and true after a scripted solve; share of valid resets |
| Quadruped and legged robot | works | no scene composer or object and fixture library a scene-composition operation (not built); no policy in the loop on GPU; no rough-terrain generator | settles (kinetic energy under 1e-3 J, penetration under 2 mm); predicate false at reset and true after a scripted solve; share of valid resets |
| Drone and aerial vehicle | works | no scene composer or object and fixture library a scene-composition operation (not built); no aerodynamics beyond MuJoCo's simple fluid forces | settles (kinetic energy under 1e-3 J, penetration under 2 mm); predicate false at reset and true after a scripted solve; share of valid resets |
| Road vehicle and driving | works | no scene composer or object and fixture library a scene-composition operation (not built); no tyre model, no road network | settles (kinetic energy under 1e-3 J, penetration under 2 mm); predicate false at reset and true after a scripted solve; share of valid resets |
| Boat and underwater vehicle | works | no scene composer or object and fixture library a scene-composition operation (not built); no buoyancy from displaced volume, no waves | settles (kinetic energy under 1e-3 J, penetration under 2 mm); predicate false at reset and true after a scripted solve; share of valid resets |
| Cloth, rope and thin shells | works | no garment-grade cloth solver; rope only as flex or tendon; the medium cannot share a scene with rigid task objects today a coupled GPU physics operation (not built) | strain under 10 percent; catenary sag for a hanging rope; the scene resets to the same state from a seed |
| Soft bodies and elastic solids | works | no FEM with material models; the medium cannot share a scene with rigid task objects today a coupled GPU physics operation (not built) | static deflection against a beam formula; volume kept; the scene resets to the same state from a seed |
| Liquids | works | only a block of fluid on a floor; no containers, inflow or rigid coupling; the medium cannot share a scene with rigid task objects today a coupled GPU physics operation (not built) | floor leakage and spread measures; dam-break front against the shallow-water speed; the scene resets to the same state from a seed |
| Granular material and powders | works | no granular material model; the medium cannot share a scene with rigid task objects today a coupled GPU physics operation (not built) | angle of repose against the friction angle; the scene resets to the same state from a seed |
| Crowds, traffic and agents | works | social-force agents only; no vehicles or learned behaviour; no task form for this system | reached and stuck shares; no agent inside an obstacle; reset reproducible from a seed |

Rare: Custom mechanism and hardware design, Soft and continuum robot, Smoke, gas and aerodynamics, Fracture and destruction, Heat and diffusion, Structures under load, Molecules and particles, Waves, optics and fields, Orbits and many-body gravity, Human body and biomechanics.

## Add complexity in this order

1. Floor, one table, primitive objects. 2. Real object meshes with convex pieces. 3. Randomised
poses. 4. Articulated fixtures. 5. The robot. 6. Cameras and lighting variation. 7. Randomised
object identity. 8. Room-scale layout. Do not move on while the current stage fails to settle.

## Sub-kinds

Pick and place · sorting and packing · bin picking from clutter · stacking and assembly ·
open/close and press (articulated fixtures) · tool use · pouring and scooping (other systems'
media in this skill) · navigation course · mobile manipulation in a room · multi-robot cell ·
obstacle course for legs or wheels · game level.

## How it is verified

Settle test (above); N-reset validity share; predicate proved both ways; a zero-action and a
random-action episode end without instability (the check mjlab's README runs before training);
the scene loads in a second reader where one is promised (URDF, SDF or USD export); a rendered
frame from each camera shows the objects (not black, not inside a wall).

## Benchmarks that exercise this

| Benchmark | Tasks | What its success check measures |
|---|---|---|
| Holodeck (`holodeck-generator`) | not counted | none; scenes are judged by human study and downstream navigation |
| Infinigen (Indoors and Articulated) (`infinigen`) | not counted | none; constraint solver for layouts, joint definitions carried by node groups |
| ProcTHOR (ProcTHOR-10K) (`procthor`) | generator; used for ObjectNav, ArmPointNav, Rearrangement | none of its own; tasks from AllenAct plugins |
| PhyScene (`physcene`) | not counted | guidance terms for collision, room layout and reachability during sampling |
| SceneEval (`sceneeval`) | 500 | metrics in configs/metrics.yaml: object count, attribute, relation, collision, support, navigability, accessibility |
| SceneBloom (`scenebloom`) | not counted | contract-guided 3D compilation checks |
| RoboGen (`robogen`) | not counted | per-substep reward functions the model writes against manipulation/gpt_reward_api.py; no fixed success predicate |
| GenSim (`gensim`) | 100 | each generated Task subclass sets goals with pose-match metrics; cliport/tasks/task.py reward(); a task counts when the oracle demo completes it |
| GenSim2 (`gensim2`) | 100 | task file names a goal state on articulated joints or object poses; checked in gensim2/env/base/base_task.py |
| RoboTwin 2.0 task and code generator (`robotwin-generator`) | 50 | check_success() of each task class in envs/<task>.py |
| Gen2Sim (`gen2sim`) | not counted | model-written reward functions per subtask |
| OMNI-EPIC (`omni-epic`) | not counted | a model-written get_success() in each environment, plus a vision-model success detector |
| Text2Sim (`text2sim`) | 42 | automatic physical and visual scorers plus a blinded user study |
| RoboCasa / RoboCasa365 (`robocasa`) | 365 | _check_success per task class using object-utility predicates (robocasa/utils/object_utils.py) and fixture state (is_open) |
| LIBERO (`libero`) | 130 | BDDL (:goal) conjunction of predicates on/in/open/close/turnon/up, evaluated in BDDLBaseDomain._check_success via envs/predicates/base_predicates.py |
| AI2-THOR Rearrangement Challenge (RoomR) (`ai2thor-rearrangement`) | 2 | per-object pose (IoU or 1 cm position) and openness match to the goal state: rearrange/environment.py, rearrange/tasks.py; %FixedStrict |

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: MuJoCo (`physics.run`, `physics.batch`, `physics.control`), `cad.build`, `mesh.collision`,
`sandbox.run` (robosuite and gymnasium are named as image components), `real2sim.reconstruct` for a
filmed room. To add: dm_control PyMJCF (compose and attach), Google Scanned Objects as MJCF,
RoboCasa fixtures and kitchens (CC BY 4.0), scene_synthesizer, Infinigen Indoors and Articulated,
reaf-sim's task form, mjlab for GPU environments, a USD and SDF export. Method to copy: SceneSmith's
staged agent loop. Refused: Isaac Sim scenes, BEHAVIOR-1K, AI2-THOR runtime, ManiSkill assets.

## Not available yet
No operation exists yet for these, which the text marks (not built): a scene-composition operation; a coupled GPU physics operation. Where a step names one, take the route it gives for today, or say the step cannot be done yet.

Task skills named here and not written yet: Robot or mechanism model, Sim-ready asset preparation.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.

Procedure in the world tree: `procedure.md` beside this page.
