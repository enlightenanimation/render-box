---
name: ale
title: Agents' Last Exam (ALE)
description: An exam of long professional tasks for agents, by discipline (public sites for health, biology and chemistry; a private robotics task repository).
aliases: agent exam incl. robotics platform, ale
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: none stated on orbit (code); task material on a gated Hugging Face dataset (assets); gated (data)
---
# Agents' Last Exam (ALE)

## What it measures

An exam of long professional tasks for agents, by discipline (public sites for health, biology and chemistry; a private robotics task repository). Its engine is public as `AgentsLastExam/orbit` (the links in the task repositories still say `ale`): it runs an agent in a sandbox, runs a verifier apart from it, and records a trace.

- **Success check:** tests/verify.py writes reward.json with reward in [0,1], in a verifier separate from the agent
- **Observations:** files and tools in a sandbox
- **Actions:** a submission folder
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** any the task image carries; MuJoCo for Render Box exports
- **Definition files:** task.toml, instruction.md, environment/Dockerfile and setup/, tests/, solution/; Orbit format schema_version 0.2, Harbor 1.x read with a warning
- **Assets come from:** hand-made

A folder (`ale-tasks-base`, `tasks/demo/*`): `task.toml`, `instruction.md`, `environment/Dockerfile` with optional `setup/setup.sh`, `tests/test.sh` and `verify.py`, `solution/solve.sh`. Material lives in `environment/assets/`, `tests/assets/` and `solution/assets/`, kept out of Git on a gated Hugging Face dataset. The verifier writes `reward.json` with `reward` in [0, 1] using the engine's checking library. `docs/specs/task-authoring.md` in Orbit is the contract: the format is Harbor's with additions; Orbit's own form is `schema_version = "0.2"`, the example base image is `container-ubuntu22-base:0.1.3`, and a Harbor `1.<n>` task loads with a warning. Orbit adds `validation/` (feedback rounds for the agent), `calibration/` (cases with expected rewards, such as empty scores 0 and oracle scores 1), GPU naming (ray-traced cameras need RT cores), snapshots and VM tasks. It refuses compose sidecars and multi-step tasks. `docs/specs/task-quality-standard.md` sets what is acceptable, including resistance to reward hacking and fair comparison of simulation results on the same hardware.

Each task's author. For robotics exports, the Render Box world.

## Build it in Render Box

Verdict: **today**. today

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Native files*, and the one benchmark Render Box exports today. Lay the world out as the skill `render-box-robotics-export` says (`ale/task.json`, `ale/instruction.md`, `visible/**`, `hidden/verify.py`, `hidden/**`, `solution/**`); make hidden instances as forks `i0..iN`; check each with `physics.run` and `physics.measure`; `world_export`; `render ale export`; `render ale lint`; prove the verifier at 0 and 1 in `sandbox.run`.

Among the exams, ALE is the only one that scores a submitted artefact and not a live episode. That suits what Render Box makes today, and it is why the others below need one more piece.

### As a task an agent is given

**Asked.** The exam's own instruction; the agent writes files into its submission folder.

**Package.** `ale/task.json`, `ale/instruction.md`, `visible/**`, `hidden/**`, `solution/solve.sh`.

**Verifier.** `render ale lint` (leak check, empty submission 0, oracle 1), then the exam's engine.

**Calls today.** `world_create`, `world_export`, `render ale export`, `render ale lint`.

**Their prompt or guide.** `AgentsLastExam/orbit` `packages/orbit-verify/AGENTS.md` (read) and 21 further AGENTS.md files (candidates).

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/ale/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Run `orbit lint` and `orbit run --agent oracle` and `--agent nop` on one exported task: lint clean, oracle 1, nop 0.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite loads the export.** On a machine with Agents' Last Exam (ALE) installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/AgentsLastExam/orbit
- Licence of code: none stated on orbit
- Licence of assets: task material on a gated Hugging Face dataset
- Licence of data: gated
- Files read: `orbit: docs/specs/task-authoring.md`; `ale-tasks-base: tasks/demo/external_assets/task.toml`; `ale-tasks-base: tasks/demo/external_assets/tests/verify.py`; `ale-tasks-base: README.md`

## Not available yet

- The exporter writes `schema_version = "1.4+ale.1"` on base image 0.1.1; Orbit's form is now 0.2 on 0.1.3, with `orbit lint`.
- No `calibration/` cases written, though the skill already proves empty = 0 and oracle = 1 by hand.
- No `validation/` stage, so tasks cannot give the agent scored feedback rounds.
- Only artifact-scored tasks: no task in which the agent drives a live simulator, since Orbit refuses sidecars and Render Box has no in-image simulator service.

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
