---
name: frontier-eng
title: Frontier-Eng
description: 47 engineering tasks scored by how far an agent improves a runnable baseline within a budget, against frozen verifiers; robotics and control is one of five categories.
aliases: frontier eng
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: not read (code); not read (assets); not read (data)
---
# Frontier-Eng

## What it measures

47 engineering tasks scored by how far an agent improves a runnable baseline within a budget, against frozen verifiers; robotics and control is one of five categories. Evaluator isolation was tightened on 16 September 2026 after manipulated scores were found.

- **Tasks:** 47
- **Success check:** frozen verifiers give a continuous score with hard feasibility limits; Medal Score against frozen baselines
- **Observations:** verifier feedback
- **Actions:** edited engineering code
- **Language instructions:** yes
- **Demonstrations:** baseline archive

## Environment

- **Engine:** task-specific simulators and verifiers
- **Definition files:** a task folder with runnable baseline code and a frozen evaluator; TASK_DETAILS.md
- **Assets come from:** hand-made

A task folder with baseline code and a frozen evaluator; `TASK_DETAILS.md` lists them; a Medal Score against frozen baselines.

Task authors.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks* for the robotics and control subset: a baseline controller or design, a `physics.run` evaluator with a continuous score, hidden instances.

## Checks

Three control tasks rebuilt; the baseline and the published best score reproduce within 2%.

## Sources

- Code: https://github.com/Einsia/Frontier-Engineering
- Paper: https://arxiv.org/abs/2604.12290
- Licence of code: not read
- Licence of assets: not read
- Licence of data: not read
- Files read: `README.md`; `TASK_DETAILS.md (tree)`; `arXiv abstract`

## Not available yet

- No continuous-score, improve-the-baseline task form in the export.
- Their task format is unread beyond the README.

What it needs, in one line: Harbor task export with a simulator service and robot tools over MCP (compose sidecar, live-episode verifier)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
