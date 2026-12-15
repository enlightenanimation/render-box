---
name: sceneeval
title: SceneEval
description: The benchmark that scores text-to-scene generators: 500 annotated descriptions and metrics for object count, attributes, relations, collision, support, navigability and accessibility.
aliases: 
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); scenes use Objaverse or 3D-FUTURE assets under their own terms (assets); annotations MIT (data)
---
# SceneEval

## What it measures

The benchmark that scores text-to-scene generators: 500 annotated descriptions and metrics for object count, attributes, relations, collision, support, navigability and accessibility. 44 stars, MIT.

- **Tasks:** 500
- **Success check:** metrics in configs/metrics.yaml: object count, attribute, relation, collision, support, navigability, accessibility
- **Observations:** none
- **Actions:** none
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** Blender for rendering and geometry checks
- **Scenes:** 500
- **Definition files:** a scene JSON per method converted by conversion/<method>/; annotations name expected objects and relations
- **Assets come from:** scanned set

`configs/metrics.yaml` and `configs/evaluation_plan/*.yaml` choose metrics; each generator's output is converted to one scene JSON (`conversion/holodeck/convert_SceneEval.py`, `input_example/LayoutVLM/scene_0.json`); Blender renders and measures.

Generators' own assets (Objaverse, 3D-FUTURE).

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Native files.* Write a converter from a Render Box world to the scene JSON; SceneEval's own code then scores it.

## Checks

Its 500 prompts through our generator and their code; compare with Holodeck's and LayoutVLM's published scores.

## Sources

- Code: https://github.com/3dlg-hcvc/SceneEval
- Paper: https://arxiv.org/abs/2503.14756
- Licence of code: MIT
- Licence of assets: scenes use Objaverse or 3D-FUTURE assets under their own terms
- Licence of data: annotations MIT
- Files read: `configs/metrics.yaml (tree)`; `conversion/holodeck/convert_SceneEval.py (tree)`; `input_example/LayoutVLM/scene_0.json (tree)`; `arXiv abstract`

## Not available yet

- No scene-JSON exporter.
- No room-scale layout solver.

What it needs, in one line: Scene exporters for layout scorers: ProcTHOR house JSON and SceneEval scene JSON; Constraint layout solver: the model writes relations (near, facing, on, against wall), a solver writes poses

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
