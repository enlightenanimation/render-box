---
name: codeactionbench
title: CodeActionBench
description: 25 manipulation tasks for agentic code-as-policy with no specialist perception, privileged state or given policies: the agent picks views, estimates 3D targets, writes and revises its policy.
aliases: 
systems: rigid-bodies-and-contact, bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: not read (code); RoboTwin assets (assets); not read (data)
---
# CodeActionBench

## What it measures

25 manipulation tasks for agentic code-as-policy with no specialist perception, privileged state or given policies: the agent picks views, estimates 3D targets, writes and revises its policy. 675 attempts over nine configurations. On a pinned RoboTwin (SAPIEN).

- **Tasks:** 25
- **Success check:** RoboTwin check_success
- **Observations:** camera images chosen by the agent
- **Actions:** agent-written policies, revised over attempts
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** SAPIEN (RoboTwin backend)
- **Robots:** dual-arm RoboTwin embodiments
- **Definition files:** backend/robotwin/envs/*.py pinned by backend/robotwin.lock.json
- **Assets come from:** scanned set

`backend/robotwin/envs/*.py` pinned by `backend/robotwin.lock.json`; `EXTENDING.md` says how to add a task.

RoboTwin objects.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks*: as for the RoboTwin generator, on MuJoCo.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/codeactionbench/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Five tasks rebuilt; their reference agent's success within 10 points.

## Sources

- Code: https://github.com/lyhkk/CodeActionBench
- Paper: https://arxiv.org/abs/2609.33807
- Licence of code: not read
- Licence of assets: RoboTwin assets
- Licence of data: not read
- Files read: `backend/robotwin.lock.json (tree)`; `backend/robotwin/envs/_GLOBAL_CONFIGS.py (tree)`; `arXiv abstract`

## Not available yet

- No dual-arm primitive layer.
- SAPIEN tasks need a rebuild or a SAPIEN exporter.

What it needs, in one line: Manipulation primitive layer as operations: pick, place, grasp proposal, inverse kinematics, collision-free planning

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
21. ManiSkill exporter: generated BaseEnv (_load_scene, _initialize_episode, evaluate) with register_env from the package (exporter, effort M)
