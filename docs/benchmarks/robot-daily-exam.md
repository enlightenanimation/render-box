---
name: robot-daily-exam
title: Robot Daily Exam
description: An agent works ten consecutive days in each of six workplaces (home, office, hospital, library, restaurant, supermarket) with a stateful user simulator and persistent physical state, and must turn feedback into notes and code.
aliases: 
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); ASSETS.md (assets); not read (data)
---
# Robot Daily Exam

## What it measures

An agent works ten consecutive days in each of six workplaces (home, office, hospital, library, restaurant, supermarket) with a stateful user simulator and persistent physical state, and must turn feedback into notes and code. Best model 31.7% in motors-only mode. MIT; engine unread.

- **Tasks:** 60
- **Success check:** stateful user simulator and physical state over 10 workdays
- **Observations:** multimodal
- **Actions:** motors-only or higher-level tools
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** not read
- **Scenes:** 6
- **Definition files:** envs/ and evals/ per workplace
- **Assets come from:** hand-made

`envs/` per workplace and `evals/`; `ASSETS.md` lists assets.

Listed in `ASSETS.md`; unread.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks*, low confidence: a persistent world is what Render Box worlds are (one version a day, state carried forward), but the user simulator and room-scale scenes are not.

## Checks

One workplace, three days: state at the start of day two equals the end of day one, byte for byte.

## Sources

- Code: https://github.com/tapeo-ai/robot-daily-exam
- Paper: https://arxiv.org/abs/2612.15352
- Licence of code: MIT
- Licence of assets: ASSETS.md
- Licence of data: not read
- Files read: `envs/README.md (tree)`; `evals/leaderboard.py (tree)`; `arXiv abstract`

## Not available yet

- No persistent multi-episode task form with carried state.
- No room-scale scene engine.
- Engine and formats unread.

What it needs, in one line: Multi-episode task form with state carried across episodes (days) and a user simulator; Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
