---
name: gensim2
title: GenSim2
description: The successor: multi-modal and reasoning models write long-horizon tasks with articulated objects on SAPIEN, and a solver for each, so demonstrations come for free.
aliases: LLM tasks with articulated objects, sim-to-real
systems: rigid-bodies-and-contact, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); PartNet-Mobility articulated objects (research terms) and other sets in repo; not re-read (assets); MIT (data)
---
# GenSim2

## What it measures

The successor: multi-modal and reasoning models write long-horizon tasks with articulated objects on SAPIEN, and a solver for each, so demonstrations come for free. Up to 100 articulated tasks over 200 objects by the abstract. 92 stars, MIT, CoRL 2024.

- **Tasks:** 100
- **Success check:** task file names a goal state on articulated joints or object poses; checked in gensim2/env/base/base_task.py
- **Observations:** point clouds and RGB-D
- **Actions:** end-effector keyframe poses solved by a keypoint motion planner
- **Language instructions:** yes
- **Demonstrations:** planner demonstrations, generated at scale; count not re-read

## Environment

- **Engine:** SAPIEN
- **Scenes:** 1
- **Objects:** 200
- **Robots:** Franka Panda
- **Definition files:** a task Python file in gensim2/env/task/ plus a solver config for the kPAM planner (gensim2/env/solver/planner.py)
- **Assets come from:** scanned set

A task is a Python file under `gensim2/env/task/` on `gensim2/env/base/base_task.py` (objects, goal joint states or poses, sub-goals) plus a solver config for a keypoint motion planner (`gensim2/env/solver/planner.py`, described in `doc/solver_creation.md`): the model names keypoints on the tool and object and writes constraints and costs for each motion stage; an optimiser turns them into end-effector keyframes. `gensim2/pipeline/agent.py` and `critic.py` run the propose, write, verify loop; a multi-modal model looks at rendered rollouts to reject wrong solutions. The paper scores generation by execution rate (pipeline runs clean) and solution rate (the solver completes the task).

PartNet-Mobility articulated objects (research terms) and rigid sets shipped in the repository (36,566 files).

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks.* (1) Articulated objects as hand-written or procedurally made MJCF with joints and limits; rigid parts from `cad.build` and `mesh.collision`. (2) Task file: goal joint ranges and object poses. (3) Keypoint constraints solved with mink and Pinocchio inside `sandbox.run`. (4) `physics.control` rolls the keyframes out; frames go to the model as the critic's evidence. (5) `physics.measure` on joint angles is the verifier.

GenSim2's key idea is that the model writes the solver as constraints, not the trajectory. Render Box has the pieces (mink, Pinocchio, `physics.control`) but only as loose libraries in a sandbox script.

### As a task an agent is given

**Asked.** For the given articulated object, write a task (open, close, turn, press) and the keypoint constraints of each sub-goal, so that a solver can plan it.

**Package.** `env/env.json`, `scene.xml`, `objects.json`, `robot.json`, `task.json`, `reset.json`, `observe.json`, `solution/constraints.json` (a list of sub-goals; each names tool and object keypoints as sites, axis constraints and the joint target), `hidden/success.json` on the joint.

**Verifier.** The solver (inverse kinematics on the constraints) drives the joint past `objects.json`'s threshold on 50 hidden starts; execution rate and solution rate reported apart, as GenSim2 does; four frames returned for the model to look at.

**Calls today.** `physics.run`, `physics.control` (step the plan), `sandbox.run` with mink for the solver.

**Their prompt or guide.** `GenSim2/GenSim2` `gensim2/env/solver/README.md` (candidate, not read); its prompt folder was not found at the guessed path.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/gensim2/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Rebuild ten GenSim2 tasks (open, close, press, turn); the keypoint solver must reach the paper's solution criterion on 50 seeds each.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (the suite ships a scripted or planned solution to follow). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (planner demonstrations, generated at scale; count not re-read), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite.** GenSim2 cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/GenSim2/GenSim2
- Paper: https://arxiv.org/abs/2410.03645
- Licence of code: MIT
- Licence of assets: PartNet-Mobility articulated objects (research terms) and other sets in repo; not re-read
- Licence of data: MIT
- Files read: `gensim2/pipeline/agent.py (tree)`; `gensim2/env/base/base_task.py (tree)`; `doc/solver_creation.md (tree)`; `arXiv abstract`

## Not available yet

- No articulated-object maker: joints, limits and MJCF or URDF from parts.
- PartNet-Mobility is research-only; an open articulated set is needed.
- No keypoint or motion-planning primitive layer as operations.
- No environment object.

What it needs, in one line: Articulated-object maker: parts to joints, limits and MJCF or URDF, with a joint sweep and axis-error check; PartNet-Mobility is research-only: an open articulated set with the same folder manifest is needed

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
21. ManiSkill exporter: generated BaseEnv (_load_scene, _initialize_episode, evaluate) with register_env from the package (exporter, effort M)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
