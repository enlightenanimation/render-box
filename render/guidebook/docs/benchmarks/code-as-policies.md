---
name: code-as-policies
title: Code as Policies (RoboCodeGen)
description: The origin of the line: a model writes Python that calls perception and control primitives.
aliases: code as policies
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: Apache-2.0 (code); Ravens-style blocks and bowls (assets); Apache-2.0 (data)
---
# Code as Policies (RoboCodeGen)

## What it measures

The origin of the line: a model writes Python that calls perception and control primitives. Evaluated on tabletop manipulation in PyBullet and on RoboCodeGen, a set of 37 function-writing problems in robot geometry and control (count and repository path recalled, not re-read). Apache-2.0.

- **Tasks:** 37
- **Success check:** unit tests for RoboCodeGen; goal-state checks for tabletop tasks
- **Observations:** object detections as text
- **Actions:** model-written Python over perception and control primitives
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** PyBullet tabletop in the released notebooks
- **Scenes:** 1
- **Robots:** UR5e
- **Definition files:** prompt files and a notebook environment; RoboCodeGen is 37 function-writing problems
- **Assets come from:** hand-made

Prompt files of example programs, a tabletop environment with a UR5e, blocks and bowls, and primitives (`get_obj_pos`, `put_first_on_second`, `parse_obj_name`, recursive function generation). Tasks are instruction templates filled with objects; success is a goal-state check. RoboCodeGen problems are scored by unit tests.

Ravens-style primitives; open.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks.* The GenSim tabletop in MJCF, the same instruction templates, and the primitives as a Python module over `physics.control` in `sandbox.run`. RoboCodeGen needs no simulator: its tests run in `sandbox.run` today.

### As a task an agent is given

**Asked.** An instruction from a template (put the red block in the blue bowl); the agent writes Python that calls perception and control primitives.

**Package.** For Render Box to produce: the tabletop package, the instruction templates in `task.json`, and the primitive set as a documented module; the submission is `policy.py`.

**Verifier.** Hidden goal-state predicate on 50 hidden rows, seen and unseen templates apart.

**Calls today.** `physics.control`, `sandbox.run`.

**Their prompt or guide.** `google-research/google-research` `code_as_policies` (prompt files recalled, not fetched).

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/code-as-policies/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Port the tabletop templates; a current model with the original prompts must reach the paper's success within 10 points on seen instructions.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** Code as Policies (RoboCodeGen) cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/google-research/google-research
- Paper: https://arxiv.org/abs/2209.07753
- Licence of code: Apache-2.0
- Licence of assets: Ravens-style blocks and bowls
- Licence of data: Apache-2.0
- Files read: `arXiv abstract`

## Not available yet

- No pick-place and perception primitive layer.
- No environment object.

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
