---
name: fusion360-gallery
title: Fusion 360 Gallery (reconstruction, assembly)
description: Human design sequences (8,625) and assemblies (8,251) from Autodesk Fusion 360, with a reconstruction gym in which an agent rebuilds a target solid by sketch and extrude actions.
aliases: CAD reconstruction gym, fusion360 gallery
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: no SPDX licence detected by GitHub (NOASSERTION) (code); human-designed CAD (assets); Autodesk non-commercial research licence (data)
---
# Fusion 360 Gallery (reconstruction, assembly)

## What it measures

Human design sequences (8,625) and assemblies (8,251) from Autodesk Fusion 360, with a reconstruction gym in which an agent rebuilds a target solid by sketch and extrude actions.

- **Success check:** IoU of reconstructed solid, exact reconstruction rate
- **Observations:** B-rep, images
- **Actions:** sketch/extrude actions
- **Language instructions:** no
- **Demonstrations:** 8.6k sequences, 8k assemblies

## Environment

- **Engine:** Fusion 360 Gym (needs Autodesk Fusion, licence-gated)
- **Definition files:** tools/fusion360gym + JSON timelines
- **Assets come from:** dataset

JSON timelines (sketch profiles, extrude operations) and B-rep files; `tools/fusion360gym` is a server inside Fusion 360 that executes actions and returns IoU.

Data under Autodesk's non-commercial research licence; the gym needs Fusion 360 itself.

## Build it in Render Box

Verdict: **blocked**. blocked.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). The same game runs on the open kernel: target solid hidden, agent submits build123d code, `cad.build` executes and `measure.mesh_match` scores. The released data cannot be used commercially, so targets are made anew.

## Checks

On self-made targets: IoU of a baseline agent's reconstructions; no comparison with the gated gym.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/AutodeskAILab/Fusion360GalleryDataset
- Paper: arxiv:2010.02392
- Licence of code: no SPDX licence detected by GitHub (NOASSERTION)
- Licence of assets: human-designed CAD
- Licence of data: Autodesk non-commercial research licence
- Files read: `README`; `LICENSE.md`

## Not available yet

- cad.build makes solids from build123d code; no sketch-and-extrude sequence or CadQuery dialect check (format exporter, effort S; CadQuery (Apache-2.0) beside build123d on the same OCCT kernel).

What it needs, in one line: commercial software in the loop; an equivalent needs an open solver

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
