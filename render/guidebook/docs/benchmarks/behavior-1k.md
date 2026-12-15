---
name: behavior-1k
title: BEHAVIOR-1K (OmniGibson, BEHAVIOR Challenge 2025)
description: 1,016 household activities (counted in the repository) defined in BDDL, 50 scenes, about 10,000 object models in about 2,000 WordNet categories, run in OmniGibson on Isaac Sim.
aliases: 1000 household activities, behavior 1k
systems: bimanual-and-mobile-manipulator, articulated-objects-and-furniture, wheeled-and-tracked-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: MIT (code); BEHAVIOR dataset: custom terms, files encrypted and usable only inside OmniGibson (assets); demos MIT on HF (behavior-1k/2025-challenge-demos) (data)
---
# BEHAVIOR-1K (OmniGibson, BEHAVIOR Challenge 2025)

## What it measures

1,016 household activities (counted in the repository) defined in BDDL, 50 scenes, about 10,000 object models in about 2,000 WordNet categories, run in OmniGibson on Isaac Sim. The 2025 challenge scores 50 activities with 10,000 teleoperated demonstrations on the R1 Pro.

- **Tasks:** 1016
- **Success check:** BDDL :goal over object states (inside, ontop, cooked, filled, open, covered...) evaluated every step: OmniGibson/omnigibson/tasks/behavior_task.py with bddl3/bddl/activity.py; partial credit = satisfied ground literals
- **Observations:** RGB-D, segmentation, proprioception, lidar
- **Actions:** joint or end-effector commands; 23-DoF whole body for R1 Pro
- **Language instructions:** yes
- **Demonstrations:** 2025 challenge: 10,000 teleoperated demos over 50 tasks, LeRobot format

## Environment

- **Engine:** Isaac Sim (OmniGibson on PhysX 5 / Omniverse)
- **Scenes:** 50
- **Objects:** ~10,000 models in ~2,000 WordNet categories
- **Robots:** R1 Pro, Tiago, Fetch, Stretch, Franka
- **Definition files:** bddl3/bddl/activity_definitions/<activity>/problem0.bddl (:objects :init :goal); scene JSON of USD objects (omnigibson/scenes/interactive_traversable_scene.py); object_states/*.py; transition_rules.py; knowledge base bddl3/bddl/generated_data/*.json
- **Assets come from:** hand-made (purchased and annotated 3D models, 50 hand-built scenes)

- Task: `bddl3/bddl/activity_definitions/<activity>/problem0.bddl` with `:objects` (WordNet synsets), `:init` (ontop, inside, inroom, filled, covered, cooked) and `:goal` (and/or/exists/forall/forpairs/forn).
- Goal check: `OmniGibson/omnigibson/tasks/behavior_task.py` grounds the goal with `bddl3/bddl/activity.py` and evaluates object states every step; the score is the fraction of satisfied ground literals.
- States: one class a state in `OmniGibson/omnigibson/object_states/` (Cooked, Frozen, Filled, Covered, Saturated, Folded, Draped, ToggledOn, Open, OnFire, Sliceable).
- State changes: `omnigibson/transition_rules.py` with recipes in `bddl3/bddl/generated_data/transition_rule_recipes.json` (slicing, cooking, mixing, washing).
- Knowledge base: `bddl3/bddl/generated_data/` (synset properties, room-object lists, substance parameters).
- Scenes: JSON listing USD objects, loaded by `scenes/interactive_traversable_scene.py`; sampled task instances are saved scene JSON.

Code MIT. Scenes and objects are purchased models, distributed encrypted and licensed for use inside OmniGibson only. Isaac Sim is licence-gated. So native files are out: this is an equivalent-tasks plan.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine (liquids, powders, cloth and heat-driven state changes); the rigid subset with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **equivalent tasks**.

1. Write the house: rooms and fixtures as MJCF in a world (hand-written today; no builder op). 2. Objects: `cad.build` for boxy furniture and containers, Blender for organic shapes, each through `mesh.collision`; drawers and doors are hand-written hinge and slide joints. 3. A filmed room instead: `video.camera_solve` -> `image.geometry` -> `real2sim.reconstruct` -> `real2sim.fit_pose`. 4. `physics.run` for a stability check, `physics.control` session for the agent loop with camera frames. 5. Translate the activity: keep the BDDL text as the task file; ground `ontop`, `inside`, `nextto`, `under`, `touching`, `open` on MuJoCo state (body poses, contacts, joint positions) in `hidden/verify.py`. 6. Export with `render ale export`. Covered today: activities whose goals use only kinematic predicates and openness.

### Worked example: BEHAVIOR-1K `bag_groceries` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `sandbox.run`: write `env/robot_stretch.xml` from a Menagerie Stretch MJCF passed as an input (the image carries robosuite arms only).
2. `cad.build` for each real fixture or container when wanted, then `mesh.collision`; this example uses box primitives.
3. `world_create` with `env/*`, `ale/task.json`, `ale/instruction.md`, `hidden/*`, `solution/solve.sh`.
4. `physics.run {model: env/scene.xml, steps: 1000, measures: [penetration, energy, speed], frames: 4, cameras: [overview]}`: the home is stable and looks right.
5. `sandbox.run`: sample `env/reset.json`, reject penetrating draws, settle, keep 50 states as `hidden/episodes.npz`; check success is false on all.
6. `physics.control` session: reset to row 0, a few steps, `frames: true` from the robot's head camera.
7. `sandbox.run`: oracle policy scored by `hidden/verify.py` (empty 0, oracle 1); `world_export`, `render ale export`, `render ale lint`.

#### Covers

The activity's objects by synset, its `:init` as a reset sampler (everything on the checkout), its `:goal` with the existential over sacks, and partial credit by clause. `Inside` is grounded as the object's origin within the sack's interior box.

#### Leaves out

OmniGibson's `Inside` uses ray casts on the container mesh, not a box (differences at the rim). The grocery-store scene, the R1 Pro robot and its 23-DoF action, soft sacks (ours are rigid tubs), and every state BEHAVIOR tracks beyond pose. Activities with `filled`, `covered`, `cooked` or `saturated` cannot be written this way: no liquid, powder or heat exists in the scene.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/behavior-1k/`.

## Checks

Take the 50 challenge activities. For each rigid-only one, replay the BDDL goal on our scene with a scripted pick-and-place expert over 20 sampled instances and require the goal check to agree with a hand-labelled end state in every case; report which of the 50 need the state layer or fluids (count unverified here).

### Prove it, step by step

1. What can be proved today is the geometry and the files: `physics.run` with `measures` penetration, energy, limits and speed on every scene you made, and the package's own verifier scoring the empty submission 0 and its oracle 1 (`render ale lint` after `render ale export`).
2. Equivalence with the original cannot be claimed: its engine is not carried and no equivalent task runs the same dynamics. Say so in the task's notes.

## Sources

- Code: https://github.com/StanfordVL/BEHAVIOR-1K
- Paper: https://arxiv.org/abs/2403.09227
- Licence of code: MIT
- Licence of assets: BEHAVIOR dataset: custom terms, files encrypted and usable only inside OmniGibson
- Licence of data: demos MIT on HF (behavior-1k/2025-challenge-demos)
- Files read: `bddl3/bddl/activity_definitions/bag_groceries/problem0.bddl`; `OmniGibson/omnigibson/tasks/behavior_task.py`; `OmniGibson/omnigibson/object_states/cooked.py`; `bddl3/bddl/generated_data/transition_rule_recipes.json`

## Not available yet

- Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules (engine, M; OmniGibson object_states + transition_rules (MIT) as the design to port)
- Liquids, powders and cloth coupled to the robot scene (fill, pour, cover, soak, fold) (engine, L; Newton (Apache-2.0) or Genesis (Apache-2.0))
- Goal language compiled to a verifier: BDDL/PDDL with quantifiers, temporal order and dependencies (task language, S; bddl (MIT); unified-planning (Apache-2.0))
- Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement (asset source, M; ProcTHOR generation code (Apache-2.0); Infinigen Indoors (BSD-3-Clause))
- Articulated furniture at home scale (fridge, cabinets, drawers, doors, microwave) with joint and handle annotations (asset source, M; cad.build part trees; MolmoSpaces converted THOR assets; Infinigen articulated generators (BSD-3-Clause))
- Checked mobile manipulators as MJCF with base, arm and grasp controllers: Stretch, Fetch, Spot arm, Tiago, R1 (asset source, S; MuJoCo Menagerie (per-model open licences))

What it needs, in one line: room-scale scenes, navmesh and fast rendering; object-state logic

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
