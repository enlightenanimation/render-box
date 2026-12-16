---
name: urdformer
title: URDFormer
description: A transformer that predicts a URDF tree for a cabinet or kitchen from one image.
aliases: image to URDF scene
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); predefined part meshes in repo (assets); MIT (data)
---
# URDFormer

## What it measures

A transformer that predicts a URDF tree for a cabinet or kitchen from one image. 207 stars, MIT, RSS 2024.

- **Success check:** part and joint prediction accuracy against labelled images
- **Observations:** one RGB image in
- **Actions:** none
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** PyBullet for viewing; URDF out
- **Definition files:** a transformer predicts a URDF tree from detected boxes; evaluate.py
- **Assets come from:** hand-made

Detected part boxes go in; link types, parents and joint parameters come out, mapped onto predefined part meshes; `evaluate.py` scores part and joint accuracy.

Predefined meshes in the repository; training pairs made by rendering procedural scenes and restyling them with image models.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent output.* `image.detect` and `image.segment` find parts; the model writes MJCF joints; `physics.control` sweeps them.

## Checks

On its test images, joint type and parent accuracy within 5 points of the paper.

## Sources

- Code: https://github.com/WEIRDLabUW/urdformer
- Paper: https://arxiv.org/abs/2405.11656
- Licence of code: MIT
- Licence of assets: predefined part meshes in repo
- Licence of data: MIT
- Files read: `evaluate.py (tree)`; `demo.py (tree)`; `arXiv abstract`

## Not available yet

- No articulated-object maker.
- No URDF writer.

What it needs, in one line: Articulated-object maker: parts to joints, limits and MJCF or URDF, with a joint sweep and axis-error check; MJCF to URDF and USD writer with convex pieces, for SAPIEN, PyBullet and Isaac loaders

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
