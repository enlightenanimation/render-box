---
name: blendergym
title: BlenderGym
description: A benchmark of 3D graphics editing by code: given a start scene program and a goal render, edit the Blender Python to match.
aliases: VLM 3D graphics editing
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: none stated (code); Infinigen-made scenes (assets); not read (data)
---
# BlenderGym

## What it measures

A benchmark of 3D graphics editing by code: given a start scene program and a goal render, edit the Blender Python to match. 245 scenes in five task types (recalled). CVPR 2025.

- **Tasks:** 245
- **Success check:** photometric and CLIP distance to the goal render
- **Observations:** start and goal renders
- **Actions:** edits to a Blender Python program
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** Blender
- **Scenes:** 245
- **Definition files:** a start script, a goal render and task type per instance
- **Assets come from:** procedural

A start script, a goal image and a task type per instance; `TaskSolver/tasksolver/agent.py` runs generator and verifier models; scoring is photometric and CLIP distance.

Infinigen-made scenes.

## Build it in Render Box

Verdict: **today**. today

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks, today.* A Blender session builds start and goal scenes from a program; `blender.render` makes the goal image; `measure.visual` and `measure.text_match` score an edit.

## Checks

Fifty instances in their format; their scorer ranks the oracle edit first.

## Sources

- Code: https://github.com/richard-guyunqi/BlenderGym-Open
- Paper: https://arxiv.org/abs/2504.01786
- Licence of code: none stated
- Licence of assets: Infinigen-made scenes
- Licence of data: not read
- Files read: `TaskSolver/tasksolver/agent.py (tree)`; `arXiv abstract`

## Not available yet

- Infinigen is not in the image for its exact scenes.

What it needs, in one line: Infinigen is not in the Blender image: procedural rooms and 18 articulated categories

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
