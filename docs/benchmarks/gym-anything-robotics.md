---
name: gym-anything-robotics
title: Gym-Anything for Robotics (RoboWorld)
description: A framework in which coding agents build whole robot simulations, and RoboWorld, the 25 simulations built with it: welding, sewing, wine pouring, forklift driving and others chosen from GDP data, with 25 test and 175 training environments.
aliases: gym anything robotics
systems: rigid-bodies-and-contact, bimanual-and-mobile-manipulator, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); third-party robot models and meshes keep their own licences, recorded beside them (assets); MIT (data)
---
# Gym-Anything for Robotics (RoboWorld)

## What it measures

A framework in which coding agents build whole robot simulations, and RoboWorld, the 25 simulations built with it: welding, sewing, wine pouring, forklift driving and others chosen from GDP data, with 25 test and 175 training environments. The best frontier model averages 0.06 reward on test, by the abstract. MIT.

- **Tasks:** 200
- **Success check:** a verifier in each simulation package; privileged state is held behind a second key
- **Observations:** camera images, proprioception
- **Actions:** robot commands through an HTTP server with policy and privileged keys
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** Newton physics; Isaac Sim renders cameras
- **Scenes:** 25
- **Robots:** single arms, bimanual arms, mobile manipulators, humanoids
- **Definition files:** environments/<sim>/ one package a simulation (physics, scene, tasks, verifiers, renderer, REPORT.pdf); src/gym_anything_robotics/env.py
- **Assets come from:** generated

`environments/<sim>/` is one package a simulation: physics, scene, tasks, verifiers, renderer and a `REPORT.pdf` on its physics, parameters, validation experiments and limits. Physics runs on Newton (liquids, cloth, molten metal, soil, soft tissue); cameras are rendered by Isaac Sim in a separate interpreter. `gar run` serves an environment over HTTP with two keys, a policy key and a privileged key (`access.py`); `evaluation.py`, `evidence.py` and `physics_trace.py` score and record. Generation is a creation and audit loop (`src/gym_anything_robotics/creation_audit`): a creation agent researches and builds, gets one blind nudge to improve, then four audit agents (qualitative, evidence, infrastructure, hack) report faults to fix. Tasks are proposed by a second agent and checked by six auditors for verifier correctness, reward quality and difficulty.

Built by the agents in code; third-party robot models keep their licences, recorded beside them.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks*, for the rigid-body part only. (1) Scene and robot as MJCF; parts by `cad.build`. (2) Tasks and verifiers as files; `physics.run` and `physics.measure` for evidence. (3) `render ale export` with hidden instances. Liquids, cloth, soil and tissue coupled to a robot have no engine here.

This is the nearest thing to Render Box that exists, and it is ahead in two ways: multiphysics, and the audit loop with a written evidence report. Render Box is ahead in three: versioned worlds with forks as hidden instances, checks that are operations and not agents' opinions, and no licence-gated renderer.

### As a task an agent is given

**Asked.** Read the action group (a job, its actions and what they need). Research it, design the simulation, build it with its tasks and checks, and write the evidence report.

**Package.** `research.md`, the full `env/`, one `task.json` and `hidden/success.json` a task, `REPORT.md` (each parameter with its source, validation experiments with stated tolerance, limits).

**Verifier.** Four audits, as theirs: qualitative (physics, realism, grounded parameters), evidence (each interaction shown), infrastructure (speed, complete interface), hack (legal actions that break it). Ours makes three of them numbers: `physics.run` measures, every mass and friction in `objects.json` cites a source, and a fuzz of legal actions that must not explode.

**Calls today.** `world_create`, `physics.run`, `physics.fit`, `physics.batch`, `sandbox.run`, world forks for each audit round.

**Their prompt or guide.** `gym-anything/robotics` `creation_audit/README.md` and `agents/README.md` (both read): three creator turns (research, build, blind nudge) and seven prompt files under `memory/`.

## Checks

Rebuild the three RoboWorld simulations that are rigid-body only; each must pass its own REPORT's validation experiments (stated quantities within stated tolerance).

### Prove it, step by step

1. What can be proved today is the geometry and the files: `physics.run` with `measures` penetration, energy, limits and speed on every scene you made, and the package's own verifier scoring the empty submission 0 and its oracle 1 (`render ale lint` after `render ale export`).
2. Equivalence with the original cannot be claimed: its engine is not carried and no equivalent task runs the same dynamics. Say so in the task's notes.

## Sources

- Code: https://github.com/gym-anything/robotics
- Paper: https://arxiv.org/abs/2610.40565
- Licence of code: MIT
- Licence of assets: third-party robot models and meshes keep their own licences, recorded beside them
- Licence of data: MIT
- Files read: `README.md`; `benchmarks/roboworld/splits/test.json (tree)`; `src/gym_anything_robotics/evaluation.py (tree)`; `arXiv abstract`

## Not available yet

- No deformable, liquid, granular or cloth physics coupled to a robot.
- No audit loop: independent agents checking a generated environment, and no per-environment evidence report.
- No environment server with a privileged key apart from the policy key.
- Isaac Sim rendering is licence-gated; Blender must stand in.

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
