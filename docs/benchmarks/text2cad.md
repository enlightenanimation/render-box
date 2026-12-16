---
name: text2cad
title: Text2CAD / DeepCAD family
description: Text, image or point cloud to parametric CAD (DeepCAD 178k models; Text2CAD 660k prompts, NeurIPS 2024; CAD-Recode 1M generated CadQuery programs).
aliases: text to parametric CAD sequence, text2cad
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: no SPDX licence detected by GitHub (NOASSERTION) (code); DeepCAD (from Onshape/ABC, research terms) (assets); CC BY-NC-SA (data)
---
# Text2CAD / DeepCAD family

## What it measures

Text, image or point cloud to parametric CAD (DeepCAD 178k models; Text2CAD 660k prompts, NeurIPS 2024; CAD-Recode 1M generated CadQuery programs). Scores: Chamfer distance, invalidity ratio, primitive F1.

- **Success check:** Chamfer distance, invalidity ratio, F1 on primitives
- **Observations:** text
- **Actions:** sketch-extrude sequence
- **Language instructions:** yes
- **Demonstrations:** 170k models, 660k prompts

## Environment

- **Engine:** CAD kernel (OCC) for eval; no physics
- **Definition files:** Evaluation/ + CadSeqProc/
- **Assets come from:** dataset

Sketch-and-extrude sequences as JSON, with `CadSeqProc/` to rebuild solids and `Evaluation/` for metrics.

DeepCAD derives from Onshape public documents via ABC; annotations CC BY-NC-SA.

## Build it in Render Box

Verdict: **today**. today.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(native files). Evaluation is geometry only, so `cad.build` plus `measure.mesh_match` covers it. New ground truth with a clean licence is what Render Box can add: programs written and checked by `cad.build`.

## Checks

Rethe builds listed below test models from their sequences and match the published Chamfer figures for a baseline.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/SadilKhan/Text2CAD
- Paper: arxiv:2409.17106
- Licence of code: no SPDX licence detected by GitHub (NOASSERTION)
- Licence of assets: DeepCAD (from Onshape/ABC, research terms)
- Licence of data: CC BY-NC-SA
- Files read: `README`; `LICENSE`

## Not available yet

- cad.build makes solids from build123d code; no sketch-and-extrude sequence or CadQuery dialect check (format exporter, effort S; CadQuery (Apache-2.0) beside build123d on the same OCCT kernel).

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
