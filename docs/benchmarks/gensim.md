---
name: gensim
title: GenSim
description: A language model writes new tabletop tasks as code for the Ravens / CLIPort benchmark on PyBullet, growing ten hand-written tasks to over 100.
aliases: LLM writes Ravens tasks
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); CLIPort and Ravens URDF assets, Apache-2.0 upstream; not re-read (assets); generated task code in repo, MIT (data)
---
# GenSim

## What it measures

A language model writes new tabletop tasks as code for the Ravens / CLIPort benchmark on PyBullet, growing ten hand-written tasks to over 100. Two modes: goal-directed (a target task is given) and exploratory (the model proposes). 364 stars, MIT, ICLR 2024 spotlight.

- **Tasks:** 100
- **Success check:** each generated Task subclass sets goals with pose-match metrics; cliport/tasks/task.py reward(); a task counts when the oracle demo completes it
- **Observations:** top-down RGB-D heightmaps
- **Actions:** pick-place pose pairs (one primitive)
- **Language instructions:** yes
- **Demonstrations:** oracle demos from the scripted pick-place oracle; count is per run

## Environment

- **Engine:** PyBullet (Ravens / CLIPort)
- **Scenes:** 1
- **Robots:** UR5e with suction
- **Definition files:** one Python file per task subclassing Task in cliport/generated_tasks/*.py, with reset(env) placing URDF assets and add_goal calls
- **Assets come from:** hand-made

The model is shown the base `Task` class (`cliport/tasks/task.py`), the asset list and a few reference tasks through `prompts/bottomup_task_generation_prompt/cliport_prompt_api_template.txt`, and writes one Python file: a `Task` subclass whose `reset(env)` adds URDF assets at sampled collision-free poses, sets `lang_goals`, and calls `add_goal(objs, matches, targ_poses, metric, ...)`. Success is the pose-match metric inside `Task.reward()` with `pos_eps` 1 cm and `rot_eps` 15 degrees. The only action is one pick-place primitive (suction UR5e), so the scripted oracle solves anything the goals express. Outputs land in `cliport/generated_tasks/`. A task library (`gensim/memory.py`) feeds accepted tasks back as examples; `gensim/critic.py` reflects on errors.

Ravens URDF templates (blocks, bowls, zones, kits, boxes) filled with size and colour. Hand-made, open.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks.* (1) Write the table, UR5e and a suction weld as MJCF; make each asset with `cad.build` and `mesh.collision`. (2) The model writes a task file: object list, placement regions, language goal, goal poses and tolerance. (3) `physics.run` proves each sampled reset is stable and not interpenetrating. (4) A scripted pick-place oracle runs in `sandbox.run` with MuJoCo and mink. (5) `physics.measure` plus a pose-match check is the verifier; `render ale export` packs it with hidden instances.

GenSim validates in three steps by its paper: syntax-correct, runtime-verified (no invented assets, code runs), task-completed (the oracle finishes). Render Box already has stricter checks for the first two (asset checks, stability, penetration) and none for the third, because it has no oracle. Its action space is one primitive; Render Box's is the whole of MuJoCo, which is why an oracle is harder here.

### As a task an agent is given

**Asked.** Propose one tabletop task that is not in `visible/task_library.json` (names, object sets and goals of the existing tasks) and write it: scene, instruction, reset range, success check and a scripted solution.

**Package.** `env/env.json`, `scene.xml`, `objects.json`, `robot.json`, `task.json`, `reset.json`, `observe.json`, `hidden/success.json` (written by the agent here, then moved out of its reach), `solution/policy.py` over the primitive `pick_place(obj, pose)`.

**Verifier.** Schema check; 50 reset draws with no penetration; success false on all 50 starts; the scripted solution reaches success on at least 45 of 50 (GenSim accepts on syntax, run and oracle completion); novelty: object set and predicate differ from every library entry.

**Calls today.** `world_create`, `physics.run` (stability, penetration), `sandbox.run` (reset draws, oracle scored by the generated verifier), `world_export`.

**Their prompt or guide.** `liruiw/GenSim` `prompts/` (12 prompt folders: bottom-up, top-down, vanilla, fine-tune; listed) and `cliport/tasks/README.md` (read).

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/gensim/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Regenerate 20 GenSim tasks from their language goals; run the scripted oracle on 50 seeds each; equal means oracle success within 5 points of CLIPort's oracle and the same goal tolerance.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (the suite ships a scripted or planned solution to follow). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (oracle demos from the scripted pick-place oracle; count is per run), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite.** GenSim cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/liruiw/GenSim
- Paper: https://arxiv.org/abs/2310.01361
- Licence of code: MIT
- Licence of assets: CLIPort and Ravens URDF assets, Apache-2.0 upstream; not re-read
- Licence of data: generated task code in repo, MIT
- Files read: `prompts/bottomup_task_generation_prompt/cliport_prompt_api_template.txt`; `cliport/generated_tasks/align_balls_in_colored_boxes.py (tree)`; `gensim/critic.py (tree)`; `arXiv abstract`

## Not available yet

- No environment object: nothing writes a `reset()` / `step()` / success class from a world.
- No reset distribution as data: placement regions with collision rejection.
- No pick-place primitive or suction model as an operation.

What it needs, in one line: Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world; Reset distribution as data: placement regions with collision rejection, sampled by seed

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
