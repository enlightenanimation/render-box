---
name: robotwin-generator
title: RoboTwin 2.0 task and code generator
description: Inside the RoboTwin 2.0 dual-arm suite on SAPIEN (50 tasks, five embodiments, 731 objects in 147 categories, 3,121 stars, MIT): a code agent writes the expert program for each task, with a vision model reading the rollout.
aliases: robotwin generator
systems: rigid-bodies-and-contact, bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); RoboTwin-OD, 731 objects in 147 categories; licence not re-read (assets); generated instructions and trajectories; licence not re-read (data)
---
# RoboTwin 2.0 task and code generator

## What it measures

Inside the RoboTwin 2.0 dual-arm suite on SAPIEN (50 tasks, five embodiments, 731 objects in 147 categories, 3,121 stars, MIT): a code agent writes the expert program for each task, with a vision model reading the rollout. The paper's table gives average success of the written programs: RoboTwin 1.0 47.4% rising to 63.9% with multi-modal feedback; 2.0 62.1% plain, 66.7% with feedback, and a 10.9-point gain overall by the abstract.

- **Tasks:** 50
- **Success check:** check_success() of each task class in envs/<task>.py
- **Observations:** multi-view RGB-D, proprioception
- **Actions:** dual-arm joint or end-effector targets through a scripted API
- **Language instructions:** yes
- **Demonstrations:** expert trajectories written by the code agent, 100k+ released; not re-read

## Environment

- **Engine:** SAPIEN
- **Objects:** 731
- **Robots:** Aloha-AgileX, ARX-X5, Franka, Piper, UR5 (five dual-arm embodiments)
- **Definition files:** envs/<task>.py subclassing Base_Task (envs/_base_task.py) with load_actors, play_once, check_success; the generator writes a gpt_<task> subclass with play_once
- **Assets come from:** scanned set

A task is `envs/<task>.py` on `envs/_base_task.py`: `load_actors()` (objects with random poses), `play_once()` (the expert), `check_success()`. The generator (`code_gen/task_generation_mm.py`, `code_gen/prompt.py`) gives the model the API (poses as 7 numbers, actor.get_functional_point, grasp, place and move calls for each arm) and asks for a `gpt_<task>` subclass that fills `play_once`; `observation_agent.py` shows frames to a vision model, which names the failed step for the next round. Instructions come from templates in `description/`. Domain randomisation (clutter, lighting, textures, table height) is config.

RoboTwin-OD: 731 annotated objects with grasp and functional points; licence not re-read. Embodiment URDFs from vendors.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks.* (1) Two arms from an open MJCF model; objects by `cad.build`, with functional points as named sites. (2) `load_actors` becomes a reset file with regions; `check_success` becomes a `physics.measure` predicate. (3) The expert program runs through mink inverse kinematics in `sandbox.run`, stepping with `physics.control`. (4) Frames at each step go back to the model.

The closest existing loop to Render Box's own: write a program, run it, look, fix. It works because the API is narrow and objects carry annotations. Bench-manip owns the suite; this file is the generator.

### As a task an agent is given

**Asked.** The environment and the instruction are given. Write `solution/policy.py` with the dual-arm primitive set (choose an arm, grasp an actor at a functional point, place at a pose, move by a displacement).

**Package.** `solution/policy.py` only; the environment is visible and fixed; functional points are named sites listed in `objects.json`.

**Verifier.** Hidden `success.json` on 50 hidden rows of `episodes.npz`; pass rate reported; on failure the frames of the failed step go back to the agent (RoboTwin's observation agent), never the predicate.

**Calls today.** `physics.control` sessions for one rollout; `sandbox.run` for the verifier.

**Their prompt or guide.** `RoboTwin-Platform/RoboTwin` `code_gen/prompt.py` (16.5 KB, read by heads: arm tags, functional points, place on top).

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/robotwin-generator/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Rebuild ten RoboTwin tasks; a written expert must pass `check_success` on 100 seeds at a rate within 10 points of the paper's per-task figure.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (the suite ships a scripted or planned solution to follow). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (expert trajectories written by the code agent, 100k+ released; not re-read), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite.** RoboTwin 2.0 task and code generator cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/RoboTwin-Platform/RoboTwin
- Paper: https://arxiv.org/abs/2506.18088
- Licence of code: MIT
- Licence of assets: RoboTwin-OD, 731 objects in 147 categories; licence not re-read
- Licence of data: generated instructions and trajectories; licence not re-read
- Files read: `code_gen/prompt.py`; `code_gen/task_generation_mm.py (tree)`; `envs/_base_task.py (tree)`; `arXiv abstract`

## Not available yet

- No dual-arm grasp and place primitive layer.
- No object set with grasp and functional-point annotations.
- No environment object.
- No demonstration writer (HDF5 or LeRobot).

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
21. ManiSkill exporter: generated BaseEnv (_load_scene, _initialize_episode, evaluate) with register_env from the package (exporter, effort M)
