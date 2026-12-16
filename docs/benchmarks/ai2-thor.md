---
name: ai2-thor
title: AI2-THOR (iTHOR, RoboTHOR, ManipulaTHOR, ArchitecTHOR)
description: The Unity household simulator behind ALFRED, TEACh, RoboTHOR, ProcTHOR and half of EmbodiedBench: 120 iTHOR rooms, 89 RoboTHOR apartments, about 3,500 object models in 125 types, discrete actions with scripted object states.
aliases: ai2 thor, interactive household
systems: bimanual-and-mobile-manipulator, drone-and-aerial-vehicle, articulated-objects-and-furniture, wheeled-and-tracked-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, mapping-localisation-and-navigation
licence: Apache-2.0 (code); Apache-2.0 (assets in repo under unity/Assets) (assets); n/a (data)
---
# AI2-THOR (iTHOR, RoboTHOR, ManipulaTHOR, ArchitecTHOR)

## What it measures

The Unity household simulator behind ALFRED, TEACh, RoboTHOR, ProcTHOR and half of EmbodiedBench: 120 iTHOR rooms, 89 RoboTHOR apartments, about 3,500 object models in 125 types, discrete actions with scripted object states.

- **Tasks:** framework; hosts ALFRED, TEACh, RoboTHOR ObjectNav, Rearrangement
- **Success check:** no built-in tasks: controller.last_event.metadata['objects'] carries isOpen, isCooked, isSliced, isDirty, isFilledWithLiquid, parentReceptacles; downstream suites test it
- **Observations:** RGB, depth, instance segmentation, full object metadata
- **Actions:** discrete MoveAhead/Rotate/Pickup/Open/Slice/Toggle...; continuous arm in ManipulaTHOR
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Unity (PhysX)
- **Scenes:** iTHOR 120 rooms, RoboTHOR 89 apartments, ArchitecTHOR 10 houses
- **Objects:** ~3,500 object models, 125 types with state flags
- **Robots:** abstract agent, LoCoBot, Stretch RE1, ManipulaTHOR arm, drone
- **Definition files:** Unity scenes and prefabs; SimObjPhysics.cs properties; ai2thor/controller.py RPC; procedural houses loaded by CreateHouse (ProceduralTools.cs)
- **Assets come from:** hand-made

- Scene: Unity scenes and prefabs; procedural houses arrive as JSON through `CreateHouse` (`unity/Assets/Scripts/ProceduralTools.cs`, `ProceduralData.cs`).
- Objects: `SimObjPhysics.cs` and `SimObjType.cs` carry type, receptacle trigger boxes and property flags (openable, pickupable, toggleable, sliceable, cookable, breakable, fillable, dirtyable).
- Interface: `ai2thor/controller.py` sends an action dict and returns `event.metadata['objects']` with isOpen, isToggled, isCooked, isSliced, isDirty, isFilledWithLiquid, parentReceptacles, plus RGB, depth and instance masks.
- Tasks and success checks live in the downstream suites, read from that metadata.

Code and assets Apache-2.0. The same houses exist as MuJoCo MJCF in MolmoSpaces (Apache-2.0 code; data ODC-By and CC-BY-4.0).

## Build it in Render Box

Verdict: **with small additions**. with small additions (THOR's states are scripted flags, so a state layer and a skill layer suffice; no new physics)

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **native files for layouts that reuse THOR assets; equivalent tasks for new assets**.

Two routes. Native: a model writes a ProcTHOR house JSON that names THOR asset ids; AI2-THOR loads it (no Render Box op runs Unity, so the check is a JSON schema lint in `sandbox.run`). Equivalent: 1. Write the house: rooms and fixtures as MJCF in a world (hand-written today; no builder op). 2. Objects: `cad.build` for boxy furniture and containers, Blender for organic shapes, each through `mesh.collision`; drawers and doors are hand-written hinge and slide joints. 3. A filmed room instead: `video.camera_solve` -> `image.geometry` -> `real2sim.reconstruct` -> `real2sim.fit_pose`. 4. `physics.run` for a stability check, `physics.control` session for the agent loop with camera frames. The verifier reads the same facts THOR reports (object in receptacle region, joint open fraction).

### Worked example: a ProcTHOR kitchen, native house JSON and MuJoCo equivalent, with the task 'apple in the fridge'

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `sandbox.run`: the house generator script (room polygon, wall list, placement of fridge and counter against walls, apple on a receptacle) writes `env/house.json` and, from the same data, `env/scene.xml`; a JSON Schema lint of the house file.
2. `sandbox.run`: write `env/robot_stretch.xml` from a Menagerie Stretch MJCF passed as an input (the image carries robosuite arms only).
3. `cad.build` for each real fixture or container when wanted, then `mesh.collision`; this example uses box primitives.
4. `world_create` with `env/*`, `ale/task.json`, `ale/instruction.md`, `hidden/*`, `solution/solve.sh`.
5. `physics.run {model: env/scene.xml, steps: 1000, measures: [penetration, energy, speed], frames: 4, cameras: [overview]}`: the home is stable and looks right.
6. `sandbox.run`: sample `env/reset.json`, reject penetrating draws, settle, keep 50 states as `hidden/episodes.npz`; check success is false on all.
7. `physics.control` session: reset to row 0, a few steps, `frames: true` from the robot's head camera.
8. `sandbox.run`: oracle policy scored by `hidden/verify.py` (empty 0, oracle 1); `world_export`, `render ale export`, `render ale lint`.

#### Covers

One room in both forms from one description: THOR can load the JSON (native, with THOR's own assets), MuJoCo runs the XML (equivalent). Openness as a hinge angle, containment as a region, and the goal THOR-based suites test (parentReceptacles and isOpen).

#### Leaves out

No Unity run exists in Render Box, so the native file is linted, not loaded. THOR's discrete actions (teleporting pickup, magic put) are not modelled: the robot must really open the door. Cooked, sliced, dirty and filled flags, multi-room plans with doors, and ProcTHOR's sampling of room specs and asset groups (one fixed layout here).

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/ai2-thor/`.

## Checks

For 20 iTHOR rooms, rebuild the room from MolmoSpaces MJCF, run a scripted open, pick and place list and compare each resulting parentReceptacles and isOpen value with THOR's own metadata for the same actions.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** AI2-THOR (iTHOR, RoboTHOR, ManipulaTHOR, ArchitecTHOR) cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/allenai/ai2thor
- Paper: https://arxiv.org/abs/1712.05474
- Licence of code: Apache-2.0
- Licence of assets: Apache-2.0 (assets in repo under unity/Assets)
- Licence of data: n/a
- Files read: `ai2thor/controller.py`; `unity/Assets/Scripts/SimObjPhysics.cs`; `unity/Assets/Scripts/ProceduralTools.cs`

## Not available yet

- Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules (engine, M; OmniGibson object_states + transition_rules (MIT) as the design to port)
- Discrete skill layer over physics (navigate-to, pick, place, open, toggle) with preconditions, as THOR and PARTNR expose (engine, M; none ready-made; mink IK in sandbox.run plus kinematic attach)
- Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement (asset source, M; ProcTHOR generation code (Apache-2.0); Infinigen Indoors (BSD-3-Clause))
- MolmoSpaces exporter: house MJCF with assets folder and benchmark episode JSON its evaluator loads (format exporter, S; molmospaces (Apache-2.0))
- Articulated furniture at home scale (fridge, cabinets, drawers, doors, microwave) with joint and handle annotations (asset source, M; cad.build part trees; MolmoSpaces converted THOR assets; Infinigen articulated generators (BSD-3-Clause))
- Semantic annotation of produced homes: category, room, receptacle surfaces, segmentation ids (asset source, S; MuJoCo segmentation render; object ids from the builder)

What it needs, in one line: room-scale scenes, navmesh and fast rendering; object-state logic

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
27. Household equivalent on MuJoCo, or ProcTHOR house JSON out using AI2-THOR's asset ids (exporter, effort L)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
