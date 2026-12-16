---
name: buildarena
title: BuildArena
description: Language-driven construction: a model assembles blocks, wheels and braces into machines that must carry, support or lift, at three levels; best model 11.5 to 21.9% by category.
aliases: 
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: not read (NOASSERTION) (code); Besiege blocks, game licence (assets); not read (data)
---
# BuildArena

## What it measures

Language-driven construction: a model assembles blocks, wheels and braces into machines that must carry, support or lift, at three levels; best model 11.5 to 21.9% by category. Built on Besiege, a commercial game. 114 stars, ICML 2026.

- **Tasks:** 9
- **Success check:** simulated transport distance, supported load or lift height; analyze/sim_*.py
- **Observations:** text state of the build
- **Actions:** block placement calls through a geometry library
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** Besiege (a commercial Unity game)
- **Definition files:** blocks/configs/*.yaml and three task categories at three levels
- **Assets come from:** hand-made

`blocks/configs/*.yaml` define parts; a spatial geometry library turns instructions into placements; `analyze/sim_transport.py`, `sim_support.py`, `sim_lift.py` score.

The game's blocks.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks* in MuJoCo: blocks as boxes with welds and hinges, powered wheels as motors; `physics.run` measures distance, load held and height.

## Checks

The nine task and level pairs rebuilt; a hand-made reference machine passes each.

## Sources

- Code: https://github.com/AI4Science-WestlakeU/BuildArena
- Paper: https://arxiv.org/abs/2510.16559
- Licence of code: not read (NOASSERTION)
- Licence of assets: Besiege blocks, game licence
- Licence of data: not read
- Files read: `README.md`; `analyze/sim_transport.py (tree)`; `blocks/configs/powered_wheel.yaml (tree)`

## Not available yet

- No block-assembly description compiled to MJCF.
- Besiege is a paid game: no native route.

What it needs, in one line: Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
27. Household equivalent on MuJoCo, or ProcTHOR house JSON out using AI2-THOR's asset ids (exporter, effort L)
