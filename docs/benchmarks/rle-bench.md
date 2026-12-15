---
name: rle-bench
title: RLE-Bench
description: A qualifying exam for coding agents as robot learning engineers: nine task families in four workflows (interactive control, policy development, perception and estimation, mechanical design), scored into one RLE Index.
aliases: rle bench
systems: rigid-bodies-and-contact, bimanual-and-mobile-manipulator, humanoid, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: licence not read; THIRD_PARTY_NOTICES.md present (code); LAFAN1 motions, Unitree G1 meshes and others under their own terms (assets); not read (data)
---
# RLE-Bench

## What it measures

A qualifying exam for coding agents as robot learning engineers: nine task families in four workflows (interactive control, policy development, perception and estimation, mechanical design), scored into one RLE Index. Runs on Harbor, live leaderboard.

- **Tasks:** 9
- **Success check:** task-specific scorers in tasks/<task>/tests (score_task.py), often in a different simulator with hidden randomisation; aggregated into an RLE Index
- **Observations:** text and images in a container workspace
- **Actions:** code, checkpoints, harnesses and mechanical designs
- **Language instructions:** yes
- **Demonstrations:** reference solutions per task

## Environment

- **Engine:** MuJoCo C and MuJoCo Warp; others per task
- **Robots:** Unitree G1, kitchen arms, mobile manipulator from a component catalogue
- **Definition files:** nine task families as Harbor 1.4 templates: task.toml.in, instruction.md.in, environment/, tests/, harness/ with MJCF assets
- **Assets come from:** hand-made

Each family is a Harbor 1.4 template under `tasks/taskNN/_template/` (`task.toml.in`, `instruction.md.in`, `tests/score_task.py`, `tests/Dockerfile`) with a `harness/` holding the simulator code and MJCF assets. Examples: task04 asks for a training pipeline for a humanoid motion-tracking policy on a LAFAN1 clip, one GPU for four hours, and scores the checkpoint in a different simulator (MuJoCo C at 2 ms against MuJoCo Warp at 5 ms) under hidden randomisation of mass, friction, gains, latency and noise. task08 asks for a mobile manipulator base built from a component catalogue (`harness/assets/mobile_manipulator_components/component_catalog.json`: profiles, mecanum wheels, battery, arm adapter, each an MJCF fragment) and scores a controlled pick. task06 estimates poses under adversarial sensing; task09 co-designs teleoperation hardware and software.

Unitree G1 meshes, LAFAN1 motion, kitchen scenes and component models, each under its own terms (`THIRD_PARTY_NOTICES.md`).

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Native files*: both simulators are the ones Render Box runs. (1) Component catalogues from `cad.build` parts with `mesh.collision` hulls as MJCF fragments. (2) Golden scenes proved by `physics.run`. (3) Hidden randomisation as instance forks. (4) Scorers as `verify.py` over `physics.measure` and `measure.trajectory`. (5) `render ale export`, which already writes Harbor's layout.

### As a task an agent is given

**Asked.** One of nine families, for example: write the training pipeline for a humanoid motion-tracking policy (one GPU, four hours); the checkpoint is scored in another simulator under hidden randomisation.

**Package.** A Harbor template a family: `task.toml`, `instruction.md`, `harness/` (simulator code and MJCF), `tests/score_task.py`; the submission is a checkpoint, a design or a controller.

**Verifier.** The family's scorer on hidden seeds; a golden submission must get its reference score and a null one 0.

**Calls today.** MJCF and reset files; `physics.batch` for open-loop checks.

**Their prompt or guide.** `RLE-Bench/RLE-Bench` (its AGENTS.md is a 14-byte pointer; `sim/libero/README.md`, `sim/perception/README.md` candidates).

## Checks

Write one new mechanical-design task in task08's form; RLE-Bench's own scorer must give the golden design its reference score and a null design 0.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (reference solutions per task), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with RLE-Bench installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/RLE-Bench/RLE-Bench
- Paper: https://arxiv.org/abs/2609.34210
- Licence of code: licence not read; THIRD_PARTY_NOTICES.md present
- Licence of assets: LAFAN1 motions, Unitree G1 meshes and others under their own terms
- Licence of data: not read
- Files read: `tasks/task04/_template/task.toml.in`; `README.md`; `tasks/task08/harness/assets/mobile_manipulator_components/component_catalog.json (tree)`; `arXiv abstract`

## Not available yet

- The export writes ALE's dialect; plain Harbor 1.4 with a prebuilt image and GPU budget needs a variant.
- No domain-randomisation spec as data (mass, friction, gains, latency).
- No trainer for the policy-development tasks' reference solutions.
- No motion library licence-cleared to stand in for LAFAN1 (its licence was not read).

What it needs, in one line: Harbor task export with a simulator service and robot tools over MCP (compose sidecar, live-episode verifier); Per-row model randomization and timed pushes: mass, friction, gains, delays, external forces (rows vary state only)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
