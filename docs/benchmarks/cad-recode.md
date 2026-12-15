---
name: cad-recode
title: CAD-Recode / cadrille
description: Reverse engineering CAD as code (ICCV 2025): a model reads a point cloud (cadrille also images and text) and writes a CadQuery program; trained on one million generated programs and tested on DeepCAD, Fusion 360 and CC3D by Chamfer distance
aliases: cad recode, point cloud or image to CadQuery
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: no SPDX licence detected by GitHub (NOASSERTION) (code); 1M procedurally generated CadQuery programs (assets); CC BY-NC (data)
---
# CAD-Recode / cadrille

## What it measures

Reverse engineering CAD as code (ICCV 2025): a model reads a point cloud (cadrille also images and text) and writes a CadQuery program; trained on one million generated programs and tested on DeepCAD, Fusion 360 and CC3D by Chamfer distance, IoU and invalid ratio.

- **Success check:** Chamfer, IoU, invalid ratio on DeepCAD, Fusion360, CC3D test sets
- **Observations:** point cloud, images, text
- **Actions:** CadQuery python
- **Language instructions:** no
- **Demonstrations:** 1M programs

## Environment

- **Engine:** CadQuery (OCC)
- **Definition files:** HF dataset + eval scripts
- **Assets come from:** procedural

A Hugging Face dataset of `.py` CadQuery programs and evaluation scripts that execute each program and compare meshes.

Generated programs CC BY-NC; test sets under their own terms.

## Build it in Render Box

Verdict: **today**. today.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(native files). Execute and score with `cad.build` and `measure.mesh_match`. Render Box can also generate the training side: programs written by a model, each checked by `cad.build`.

## Checks

Execute 1,000 dataset programs after dialect translation; all must build, and Chamfer to their meshes must be near zero.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/filaPro/cad-recode
- Paper: arxiv:2412.14042
- Licence of code: no SPDX licence detected by GitHub (NOASSERTION)
- Licence of assets: 1M procedurally generated CadQuery programs
- Licence of data: CC BY-NC
- Files read: `README`; `LICENSE.md`

## Not available yet

- cad.build makes solids from build123d code; no sketch-and-extrude sequence or CadQuery dialect check (format exporter, effort S; CadQuery (Apache-2.0) beside build123d on the same OCCT kernel).

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
