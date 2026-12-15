---
name: bi-dexhands
title: Bi-DexHands
description: 20 two-handed dexterous tasks for a pair of Shadow Hands (PKU, 2022; Apache-2.0; 1,127 stars): hand over, catch, open door, scissors, pen cap, bottle cap, lift pot, stack blocks.
aliases: bi dexhands, bimanual dexterous
systems: fixed-base-arm-and-gripper, dexterous-hand, bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: Apache-2.0 (code); Shadow hand and object models (YCB and SAPIEN-derived, terms not read) (assets); none (data)
---
# Bi-DexHands

## What it measures

20 two-handed dexterous tasks for a pair of Shadow Hands (PKU, 2022; Apache-2.0; 1,127 stars): hand over, catch, open door, scissors, pen cap, bottle cap, lift pot, stack blocks. Isaac Gym, which is licence-gated and frozen.

- **Tasks:** 20
- **Success check:** object reaches goal pose within thresholds
- **Observations:** state or point cloud
- **Actions:** joint targets
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Isaac Gym
- **Scenes:** 20
- **Objects:** unclear
- **Robots:** two Shadow hands
- **Definition files:** Isaac Gym task classes
- **Assets come from:** hand-made and scanned

A vectorised task class per file `bidexhands/tasks/shadow_hand_*.py`, a config YAML each, and assets as MJCF and URDF under `assets/mjcf/` (OpenAI hand assets, PartNet-Mobility-derived articulated objects such as `scissors/10495`, YCB).

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*. The assets are already MJCF. Menagerie has the Shadow Hand; objects from `cad.build`; `physics.batch` (MuJoCo Warp) replaces Isaac Gym's parallel stepping; success thresholds re-stated per task.

## Checks

Train PPO with the paper's settings on three tasks: return curve reaches the paper's plateau within 20% at equal samples.

## Sources

- Code: https://github.com/PKU-MARL/DexterousHands
- Paper: https://arxiv.org/abs/2206.08686
- Licence of code: Apache-2.0
- Licence of assets: Shadow hand and object models (YCB and SAPIEN-derived, terms not read)
- Licence of data: none
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Open replacements for the PartNet-Mobility objects.
- Parallel scale: Isaac Gym ran thousands of hands; check `physics.batch` row limits for contact-rich hands.

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
