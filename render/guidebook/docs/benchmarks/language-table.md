---
name: language-table
title: Language-Table
description: Pushing blocks on a board from language, with the largest language-labelled robot set of its time: 442,000 real and 181,000 simulated episodes (Google, 2022; Apache-2.0 code, CC BY 4.0 data; 368 stars).
aliases: language table, language-conditioned pushing
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); Apache-2.0 in repo (assets); CC BY 4.0 (442K real + 181K sim episodes) (data)
---
# Language-Table

## What it measures

Pushing blocks on a board from language, with the largest language-labelled robot set of its time: 442,000 real and 181,000 simulated episodes (Google, 2022; Apache-2.0 code, CC BY 4.0 data; 368 stars). PyBullet; an xArm with a stick; 2-D actions.

- **Tasks:** 9
- **Success check:** reward classes in language_table/environments/rewards/*.py (block2block, block2absolutelocation, separate, point2block...)
- **Observations:** RGB 180x320
- **Actions:** 2-D planar delta
- **Language instructions:** yes
- **Demonstrations:** 623K language-labelled episodes, RLDS

## Environment

- **Engine:** PyBullet
- **Scenes:** 1 board
- **Objects:** 8 blocks (4 colours x shapes)
- **Robots:** xArm6 with cylinder tool
- **Definition files:** LanguageTable env + reward class per task family + block modes; assets in environments/assets
- **Assets come from:** hand-made

`language_table/environments/language_table.py`, a reward class per instruction family in `language_table/environments/rewards/` (15 files: block to block, block to location, separate, point to block), block sets in `environments/blocks.py`, assets in `environments/assets/`.

## Build it in Render Box

Verdict: **today**. today.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*. Eight block shapes from `cad.build`; a planar pusher; rewards are distances between block centres. `physics.batch` for volume.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/language-table/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Scripted pusher on 100 episodes a reward family: success within 5 points of the oracle in the original.

## Sources

- Code: https://github.com/google-research/language-table
- Paper: arxiv.org/abs/2210.06407
- Licence of code: Apache-2.0
- Licence of assets: Apache-2.0 in repo
- Licence of data: CC BY 4.0 (442K real + 181K sim episodes)
- Files read: `language_table/environments/rewards`; `language_table/environments/assets`

## Not available yet

Nothing of weight; the value of the original is its real data, which a simulator does not replace.

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
