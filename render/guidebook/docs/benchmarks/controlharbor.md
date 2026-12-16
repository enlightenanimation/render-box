---
name: controlharbor
title: ControlHarbor
description: Control design by coding agents as a chance-constrained feasibility problem: 44 tasks over 13 plants, including MuJoCo hopper, walker and humanoid.
aliases: 
systems: rigid-bodies-and-contact, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: not read (code); not read (assets); not read (data)
---
# ControlHarbor

## What it measures

Control design by coding agents as a chance-constrained feasibility problem: 44 tasks over 13 plants, including MuJoCo hopper, walker and humanoid. Abstract only.

- **Tasks:** 44
- **Success check:** chance-constrained feasibility over sampled conditions
- **Observations:** plant model and specification
- **Actions:** a controller
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** MuJoCo for hopper, walker, humanoid; other plants in code
- **Scenes:** 13
- **Robots:** hopper, walker, humanoid
- **Definition files:** Harbor-style tasks by its name; not read
- **Assets come from:** hand-made

Unknown; Harbor tasks by its name.

Standard plants.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Native plants*: the MuJoCo models run in `physics.run` today; a controller is scored over sampled conditions with `physics.batch` rows.

## Checks

Three MuJoCo plants; a reference controller meets the stated constraint rate over 1,000 samples.

## Sources

- Code: none found
- Paper: https://arxiv.org/abs/2611.16867
- Licence of code: not read
- Licence of assets: not read
- Licence of data: not read
- Files read: `arXiv abstract`

## Not available yet

- No closed-loop controller rollouts in `physics.batch`.
- No plain Harbor export.

What it needs, in one line: Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl); Harbor task export with a simulator service and robot tools over MCP (compose sidecar, live-episode verifier)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
