---
name: holodeck-generator
title: Holodeck
description: A language model designs a whole house from a prompt for AI2-THOR.
aliases: holodeck generator, LLM-generated 3D houses
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: Apache-2.0 (code); Objaverse subset (objathor), per-object CC licences (assets); Apache-2.0 (data)
---
# Holodeck

## What it measures

A language model designs a whole house from a prompt for AI2-THOR. 586 stars, Apache-2.0, CVPR 2024. Judged by human preference against ProcTHOR and by zero-shot object navigation.

- **Success check:** none; scenes are judged by human study and downstream navigation
- **Observations:** RGB, depth
- **Actions:** discrete navigation and interaction
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** AI2-THOR (Unity)
- **Objects:** 50000
- **Robots:** AI2-THOR agents
- **Definition files:** one house JSON in AI2-THOR format written by ai2holodeck/generation/holodeck.py from model-chosen rooms, doors, windows, object picks and layout constraints solved by search or MILP
- **Assets come from:** generated

`ai2holodeck/generation/holodeck.py` chains modules, each one model call with a prompt from `prompts.py`: floor plan (`rooms.py`), walls, doors, windows, object selection (`object_selector.py`, retrieval by CLIP and sentence embeddings in `objaverse_retriever.py`), then placement. The model does not write coordinates: it writes relational constraints (near, facing, aligned, edge) and a depth-first search or MILP (`floor_objects.py`, `milp_utils.py`) finds positions; small objects are dropped on receptacles by physics. Output is one ProcTHOR-format house JSON starting from `empty_house.json`.

About 50,000 Objaverse assets annotated and converted for AI2-THOR (objathor); each asset keeps its own CC licence.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks*, or *native files* once a house-JSON exporter exists. (1) Model writes rooms and constraints. (2) A solver in `sandbox.run` places furniture. (3) Blender builds walls and openings; objects by `cad.build`, Blender or the library. (4) `physics.run` settles small objects. (5) MJCF out for manipulation in one room; the JSON for AI2-THOR.

Holodeck shows the pattern that works for layout: the model writes constraints, a solver writes numbers. Render Box asks the model for numbers and checks after.

### As a task an agent is given

**Asked.** Build the home described in `visible/request.txt`: rooms, doors, windows, objects, and the relations between them.

**Package.** `env/layout.json` (rooms as polygons, openings, objects with relations: against wall, near, facing, on top of, aligned), the solved `scene.xml`, `objects.json` with how each object was made.

**Verifier.** Share of relations satisfied; no penetration; every room reachable through a door on a floor grid; each object moves under 2 cm in a drop test; the hidden checklist of room types and object categories from the request.  # unverified: the 2 cm figure is ours

**Calls today.** `cad.build` or Blender for objects, `mesh.collision`, `physics.run` (drop test), `sandbox.run` (relation and reach checks).

**Their prompt or guide.** `allenai/Holodeck` `ai2holodeck/generation/prompts.py` (19.9 KB, read by heads: floor plan, wall height, doorway, window, object selection, constraints).

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/holodeck-generator/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Generate 50 houses from Holodeck's prompts; every one loads in AI2-THOR's loader with no collision at rest, and SceneEval's object-count and relation metrics match Holodeck's own within 5 points.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** Holodeck cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/allenai/Holodeck
- Paper: https://arxiv.org/abs/2312.09067
- Licence of code: Apache-2.0
- Licence of assets: Objaverse subset (objathor), per-object CC licences
- Licence of data: Apache-2.0
- Files read: `ai2holodeck/generation/holodeck.py (tree)`; `ai2holodeck/generation/prompts.py (tree)`; `ai2holodeck/generation/milp_utils.py (tree)`; `arXiv abstract`

## Not available yet

- No room-scale layout solver or house-JSON exporter.
- No large open object library with sizes and placement annotations.
- No navigation mesh or fast renderer for room-scale agents.

What it needs, in one line: Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement; MolmoSpaces exporter: house MJCF with assets folder and benchmark episode JSON its evaluator loads

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
27. Household equivalent on MuJoCo, or ProcTHOR house JSON out using AI2-THOR's asset ids (exporter, effort L)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
