---
name: real2simlab
title: Real2SimLab
description: One platform over six real-to-sim benchmarks (Physics-IQ, Video2World, 4DCodeBench, PhysCodeGym, PhySimCode, IRIS) and a synthetic suite: a coding agent turns a recording into a simulation program, the program is frozen, re-run offline and 
aliases: 
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: licence file present, not read (code); videos of each benchmark under their own terms (assets); not read (data)
---
# Real2SimLab

## What it measures

One platform over six real-to-sim benchmarks (Physics-IQ, Video2World, 4DCodeBench, PhysCodeGym, PhySimCode, IRIS) and a synthetic suite: a coding agent turns a recording into a simulation program, the program is frozen, re-run offline and scored by each benchmark's own scorer. Runs every Harbor agent.

- **Success check:** each benchmark's own official scorer re-run offline on the delivered program
- **Observations:** a video recording
- **Actions:** a simulation program
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** per benchmark: Blender, ManiSkill, Matplotlib, PyBullet runtimes
- **Definition files:** one task format and record format over Physics-IQ, Video2World, 4DCodeBench, PhysCodeGym, PhySimCode, IRIS and a synthetic suite; Harbor agents
- **Assets come from:** scanned set

A task format and record format of its own (`docs/spec/`), `examples/make_puck_task.py` for a synthetic task; runtimes per task (Blender, ManiSkill, Matplotlib).

Each benchmark's recordings.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Here Render Box is the examinee's toolbox: its real-to-sim ops are what an agent would call. To produce tasks: film or simulate an event with known truth (`physics.run`), render it, and write the task in the Lab's format.

## Checks

Enter a Render Box-backed agent on Physics-IQ through the Lab; make 20 synthetic tasks with exact truth and score the oracle at 1.

## Sources

- Code: https://github.com/Real2SimHub/Real2SimLab
- Paper: https://arxiv.org/abs/2611.34849
- Licence of code: licence file present, not read
- Licence of assets: videos of each benchmark under their own terms
- Licence of data: not read
- Files read: `README.md`; `examples/make_puck_task.py (tree)`; `arXiv abstract`

## Not available yet

- No exporter to the Lab's task format.
- The real-to-sim ops fit static scenes; no op fits a moving event's dynamics from video except `physics.fit` with a given target motion.

What it needs, in one line: Harbor task export with a simulator service and robot tools over MCP (compose sidecar, live-episode verifier)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
21. ManiSkill exporter: generated BaseEnv (_load_scene, _initialize_episode, evaluate) with register_env from the package (exporter, effort M)
