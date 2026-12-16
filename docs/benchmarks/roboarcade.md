---
name: roboarcade
title: RoboARCade
description: Agentic robot control: the model is the policy.
aliases: 
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: not read (code); built on open benchmarks; not read (assets); not read (data)
---
# RoboARCade

## What it measures

Agentic robot control: the model is the policy. Long-horizon manipulation on three embodiments, made harder by widening start conditions; the best agent scores 49.8%. Everything runs on MuJoCo; each task is a self-contained data pack; agents connect through interchangeable interfaces (a text one and a richer visual one). No repository was found; read from the abstract only.

- **Success check:** per-task checks in each data pack
- **Observations:** state or a richer visual interface
- **Actions:** low-level commands from the agent acting as the policy
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** MuJoCo
- **Robots:** three embodiments
- **Definition files:** each task a self-contained data pack on one MuJoCo backend with interchangeable agent interfaces
- **Assets come from:** hand-made

By the abstract: a data pack a task (scene, robot, reset range, check) on one MuJoCo backend, and an interface layer between agent and simulator. File names are unknown until the release is read.

Built on open-source benchmarks; not read.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Native files*, in principle the closest of all: one engine, the one Render Box runs, and tasks as data. (1) MJCF scene and robot. (2) Reset ranges as data. (3) A check as code. (4) Pack and serve through `physics.control`, which is already an observe-act interface with frames.

### As a task an agent is given

**Asked.** A long-horizon manipulation instruction; the agent acts step by step through a text or a visual interface.

**Package.** By the abstract, one data pack a task (scene, robot, reset range, check) on MuJoCo: the package of the skill section 3 as it stands.

**Verifier.** The pack's check on hidden rows, with widened start ranges as the harder split.

**Calls today.** `physics.control` sessions already give step, observation and frames.

**Their prompt or guide.** none found.

## Checks

When the release appears, load one of our packs in its runner and replay a reference trajectory to the same score.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite loads the export.** On a machine with RoboARCade installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: none found
- Paper: https://arxiv.org/abs/2611.08209
- Licence of code: not read
- Licence of assets: built on open benchmarks; not read
- Licence of data: not read
- Files read: `arXiv abstract`

## Not available yet

- The data-pack format is unread: no repository found.
- No environment object and no reset distribution as data.
- `physics.control` costs a call a step; long horizons need a session.

What it needs, in one line: Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world; Reset distribution as data: placement regions with collision rejection, sampled by seed

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
