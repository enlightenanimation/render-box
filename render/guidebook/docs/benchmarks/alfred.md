---
name: alfred
title: ALFRED
description: Language-instructed household tasks in AI2-THOR 2.1.0: 7 task types, 120 rooms, 8,055 expert trajectories with 25,743 annotations; the reference long-horizon instruction benchmark.
aliases: language instructions to household actions
systems: bimanual-and-mobile-manipulator, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: MIT (code); Apache-2.0 (AI2-THOR) (assets); MIT (data)
---
# ALFRED

## What it measures

Language-instructed household tasks in AI2-THOR 2.1.0: 7 task types, 120 rooms, 8,055 expert trajectories with 25,743 annotations; the reference long-horizon instruction benchmark.

- **Tasks:** 7
- **Success check:** gen/goal_library.py PDDL-style goal conditions per task type; env/tasks.py goal_conditions_met() on THOR metadata; goal-condition success and path-length-weighted score
- **Observations:** egocentric RGB 300x300
- **Actions:** 13 discrete actions plus an interaction mask
- **Language instructions:** yes
- **Demonstrations:** 8,055 expert trajectories, 25,743 language annotations

## Environment

- **Engine:** Unity (AI2-THOR 2.1.0)
- **Scenes:** 120
- **Objects:** 84 pickupable and receptacle types
- **Robots:** abstract agent
- **Definition files:** traj_data.json per trajectory (scene num, object_poses, dirty_and_empty, init_action, pddl_params, plan); gen/planner/domains/PutTaskExtended_domain.pddl for the FF planner; env/thor_env.py
- **Assets come from:** hand-made (iTHOR)

- Episode: `traj_data.json` (scene number, object_poses, dirty_and_empty, init_action, `pddl_params` naming object, receptacle and toggle targets, the planner's high and low-level plan, annotations).
- Goals: `gen/goal_library.py`, PDDL goal text a task type (pick_and_place_simple, pick_clean_then_place, pick_heat, pick_cool, look_at_obj_in_light, pick_two, stack).
- Success: `env/tasks.py` `goal_conditions_met()` reads THOR metadata (inReceptacle, isClean, isHeated, isCool, isToggled, isSliced); goal-condition success and path-length-weighted scores.
- Expert: FF planner over `gen/planner/domains/PutTaskExtended_domain.pddl`.

Code and data MIT; simulator and assets Apache-2.0.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **native files for new tasks in the existing rooms; equivalent tasks for new homes**.

Equivalent: kitchens and bathrooms as MJCF houses; the seven goal templates grounded in `hidden/verify.py`; heat, cool, clean and slice as state flags set when an object is in the microwave or fridge region, under a running tap, or touched by a held knife. Native: `traj_data.json` files over iTHOR rooms can be written by a model today and checked by ALFRED's own replay script.

### Worked example: ALFRED `pick_heat_then_place_in_recep` with an object-state layer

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

One of ALFRED's seven task types with its two goal conditions, and the smallest honest version of an object state: `heated` is a latched flag set by a rule over geometry and joints, kept by the verifier, exactly as AI2-THOR scripts it. Cool (fridge), clean (sink with tap on) and toggled follow the same pattern; sliced needs a mesh swap.

#### Leaves out

ALFRED's 13 discrete actions and interaction masks (our robot acts in joint space), its 120 rooms and 84 object types, the expert FF planner, language annotations by people, and the path-length-weighted score. The flag lives in the verifier only: an agent cannot observe 'heated' except by what it did, where THOR reports it in metadata.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/alfred/`.

## Checks

Replay 100 ALFRED expert plans (high-level actions) in the equivalent rooms and require the same goal-condition counts step by step as `env/tasks.py` reports in THOR.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (the suite ships a scripted or planned solution to follow). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (8,055 expert trajectories, 25,743 language annotations), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite.** ALFRED cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/askforalfred/alfred
- Paper: https://arxiv.org/abs/1912.01734
- Licence of code: MIT
- Licence of assets: Apache-2.0 (AI2-THOR)
- Licence of data: MIT
- Files read: `gen/goal_library.py`; `env/tasks.py`; `gen/planner/domains/PutTaskExtended_domain.pddl`

## Not available yet

- Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules (engine, M; OmniGibson object_states + transition_rules (MIT) as the design to port)
- Discrete skill layer over physics (navigate-to, pick, place, open, toggle) with preconditions, as THOR and PARTNR expose (engine, M; none ready-made; mink IK in sandbox.run plus kinematic attach)
- Goal language compiled to a verifier: BDDL/PDDL with quantifiers, temporal order and dependencies (task language, S; bddl (MIT); unified-planning (Apache-2.0))
- Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement (asset source, M; ProcTHOR generation code (Apache-2.0); Infinigen Indoors (BSD-3-Clause))

What it needs, in one line: Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules; Discrete skill layer over physics (navigate-to, pick, place, open, toggle) with preconditions, as THOR and PARTNR expose

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
27. Household equivalent on MuJoCo, or ProcTHOR house JSON out using AI2-THOR's asset ids (exporter, effort L)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
