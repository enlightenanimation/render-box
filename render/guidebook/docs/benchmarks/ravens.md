---
name: ravens
title: Ravens / CLIPort tasks
description: Ten tabletop rearrangement tasks for a UR5 with suction (Google, 2020; Apache-2.0; 627 stars), extended with language goals by CLIPort (550 stars).
aliases: ravens, top-down pick-place
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); Apache-2.0 in repo (URDF templates) (assets); generated (data)
---
# Ravens / CLIPort tasks

## What it measures

Ten tabletop rearrangement tasks for a UR5 with suction (Google, 2020; Apache-2.0; 627 stars), extended with language goals by CLIPort (550 stars). The base of VIMA-Bench, GenSim and LoHoRavens. PyBullet.

- **Tasks:** 10
- **Success check:** goal list of object-pose matches / zone coverage with partial credit (ravens/tasks/task.py reward)
- **Observations:** 3 RGB-D -> top-down heightmap
- **Actions:** pick pose + place pose
- **Language instructions:** yes
- **Demonstrations:** scripted oracle, any count

## Environment

- **Engine:** PyBullet
- **Scenes:** 1 tabletop
- **Objects:** blocks, kits, boxes, rope, piles
- **Robots:** UR5e suction
- **Definition files:** ravens/tasks/<task>.py (reset() adds URDFs and goals) + ravens/environments/assets; CLIPort adds language goals (cliport/tasks/*.py)
- **Assets come from:** hand-made

`ravens/tasks/<task>.py`: `reset()` adds URDF objects from `ravens/environments/assets/` and appends goals (object ids, target poses, match tolerance, or zone coverage); `ravens/tasks/task.py` scores partial credit as the fraction of goals met; an oracle picks and places. Observations are three RGB-D cameras fused to a top-down height map; an action is a pick pose and a place pose.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*. Blocks, kits, boxes and bowls are `cad.build` one-liners. Goals map to pose matches on the final state. The height map is a Blender or MuJoCo top-down depth render.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/ravens/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Oracle on 100 seeds a task: mean reward within 0.05 of the original oracle's.

## Sources

- Code: https://github.com/google-research/ravens
- Paper: arxiv.org/abs/2010.14406 ; arxiv.org/abs/2109.12098
- Licence of code: Apache-2.0
- Licence of assets: Apache-2.0 in repo (URDF templates)
- Licence of data: generated
- Files read: `ravens/tasks/task.py`; `cliport/tasks/align_box_corner.py`

## Not available yet

- A suction primitive.
- Rope and piles of small objects (two of the ten tasks): rope as a MuJoCo cable; hundreds of loose pieces are slow.

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
