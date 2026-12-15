---
name: virtualhome
title: VirtualHome (and Watch-And-Help, C-WAH)
description: Household activities as programs over a scene graph: about 550 activities and 2,821 programs, 7 apartments (50 in v2.3), humanoid avatars in Unity; the base of Watch-And-Help and of most early LLM planners.
aliases: household programs, virtualhome
systems: bimanual-and-mobile-manipulator, humanoid, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: MIT (code); Unity executable only; assets not redistributable as source (assets); CC-BY-NC-SA-4.0 (programs dataset) (data)
---
# VirtualHome (and Watch-And-Help, C-WAH)

## What it measures

Household activities as programs over a scene graph: about 550 activities and 2,821 programs, 7 apartments (50 in v2.3), humanoid avatars in Unity; the base of Watch-And-Help and of most early LLM planners.

- **Tasks:** ~550 activities (2,821 programs); WAH 5 task families
- **Success check:** goal = set of graph predicates (on, inside, state) checked on the environment graph: simulation/evolving_graph/execution.py, check_programs.py
- **Observations:** scene graph, RGB, depth, segmentation, pose
- **Actions:** script steps [Verb] <object> (id): 12+ atomic actions
- **Language instructions:** yes
- **Demonstrations:** 2,821 crowd-written programs

## Environment

- **Engine:** Unity (animated humanoids, no robot physics) + pure-Python EvolvingGraph
- **Scenes:** 7 apartments (50 in v2.3)
- **Objects:** ~350 classes with properties and states
- **Robots:** humanoid avatars
- **Definition files:** environment graph JSON (nodes: class_name, states, properties; edges: ON, INSIDE, CLOSE, FACING) + program script text; resources/properties_data.json, object_states.json, object_script_placing.json
- **Assets come from:** hand-made

- World: an environment graph JSON, nodes with class_name, states (OPEN, CLOSED, ON, OFF, CLEAN, DIRTY) and properties (GRABBABLE, CAN_OPEN, HAS_SWITCH), edges ON, INSIDE, CLOSE, FACING, BETWEEN.
- Vocabulary: `virtualhome/resources/properties_data.json`, `object_states.json`, `object_script_placing.json`.
- Program: lines `[Verb] <object> (id)`; preconditions and effects in `simulation/evolving_graph/execution.py`, validity in `check_programs.py`.
- Goal: a set of graph predicates with counts.

Code MIT; the Unity build is a binary; programs CC-BY-NC-SA-4.0.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **native files for the graph simulator; equivalent for the Unity one**.

The symbolic simulator needs no Unity. 1. Build the home (MJCF or Blender). 2. Derive the graph from geometry: ON and INSIDE from regions and contacts, CLOSE from distance. 3. Write graph JSON and goal predicates; EvolvingGraph executes programs on it. 4. For pictures, render the same home in Blender with `human.build` figures.

### Worked example: a VirtualHome activity as graph, program and goal

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. Build the home as MJCF in a world, with `room_*`, `*_top` and `*_inside` region sites (see the `ai2-thor` example).
2. `physics.run` on the home: stable, nothing interpenetrating.
3. `sandbox.run`: `env/derive_graph.py scene.xml properties_data.json graph.json` turns geometry into the environment graph.
4. A model writes `ale/instruction.md`, `hidden/goal.json` and the oracle `solution/program.txt` (shown as `env/program.txt`).
5. `sandbox.run`: `hidden/verify.py` on an empty submission (0) and on the oracle (1).
6. `world_export`, `render ale export`, `render ale lint`. Pictures of the activity: `blender.render` of the same home with a `human.build` figure.

#### Covers

VirtualHome's three files: the environment graph (nodes with states and properties, edges ON and INSIDE), the program in its
script syntax, and a goal as graph predicates. The agent submits a program, which is how language-model planners are scored on it.

#### Leaves out

The Unity renderer and animated avatars, most of the 12+ actions and their preconditions, CLOSE and FACING edges, the 7 apartments
and about 350 object classes, and Watch-And-Help's two-agent setting. For exact scoring use the suite's own EvolvingGraph in a runtime image.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/virtualhome/`.

## Checks

Run the 2,821 original programs' executability check on graphs of 20 produced homes and compare the executable fraction with the original apartments.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (2,821 crowd-written programs), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite.** VirtualHome (and Watch-And-Help, C-WAH) cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/xavierpuigf/virtualhome
- Paper: https://arxiv.org/abs/1806.07011
- Licence of code: MIT
- Licence of assets: Unity executable only; assets not redistributable as source
- Licence of data: CC-BY-NC-SA-4.0 (programs dataset)
- Files read: `virtualhome/simulation/evolving_graph/execution.py`; `virtualhome/resources/object_states.json`; `virtualhome/resources/properties_data.json`

## Not available yet

- Symbolic home exporters: VirtualHome environment graph JSON and TextWorld PDDL game files (format exporter, S; VirtualHome EvolvingGraph (MIT); TextWorld (MIT))
- Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules (engine, M; OmniGibson object_states + transition_rules (MIT) as the design to port)
- Animated human avatars inside the simulated home as partners or obstacles (engine, M; human.build + motion.match figures replayed as MuJoCo mocap bodies)
- Goal language compiled to a verifier: BDDL/PDDL with quantifiers, temporal order and dependencies (task language, S; bddl (MIT); unified-planning (Apache-2.0))

What it needs, in one line: room-scale scenes, navmesh and fast rendering; object-state logic

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
27. Household equivalent on MuJoCo, or ProcTHOR house JSON out using AI2-THOR's asset ids (exporter, effort L)
