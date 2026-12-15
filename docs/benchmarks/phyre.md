---
name: phyre
title: PHYRE
description: Fifty 2D physical-reasoning templates, 100 tasks each (NeurIPS 2019): place one or two balls so that two marked objects end up touching.
aliases: 2D physical reasoning
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: Apache-2.0 (code); procedural task templates (assets); none (data)
---
# PHYRE

## What it measures

Fifty 2D physical-reasoning templates, 100 tasks each (NeurIPS 2019): place one or two balls so that two marked objects end up touching.

- **Tasks:** 50
- **Success check:** two target bodies touching for 3 s
- **Observations:** scene image
- **Actions:** place 1-2 balls
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Box2D
- **Definition files:** src/python/phyre/creator + data/task_scripts/main/task*.py templates
- **Assets come from:** procedural

`data/task_scripts/main/task000NN.py` builds a template with the creator API (`src/python/phyre/creator/`); `src/python/phyre/action_simulator.py` runs Box2D and returns solved or not (contact held for three seconds).

Procedural. Code Apache-2.0.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Planar rigid bodies are an MJCF with planar joints; `physics.batch` can try thousands of ball placements in one call, since nothing is controlled after release. The verifier reads contact duration from `physics.measure`.

## Checks

Solve rate of random actions per template (their stated baseline) within 2 points.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/facebookresearch/phyre
- Paper: arxiv:1908.05656
- Licence of code: Apache-2.0
- Licence of assets: procedural task templates
- Licence of data: none
- Files read: `README`; `LICENSE`

## Not available yet

- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).

What it needs, in one line: No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
