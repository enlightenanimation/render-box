---
name: real2code
title: Real2Code
description: Reconstructs articulated objects by code generation: parts are segmented and reduced to oriented boxes, and a fine-tuned code model writes the joints over them; up to 10 parts.
aliases: articulation as code
systems: rigid-bodies-and-contact, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: none stated (code); PartNet-Mobility (research terms) (assets); none stated (data)
---
# Real2Code

## What it measures

Reconstructs articulated objects by code generation: parts are segmented and reduced to oriented boxes, and a fine-tuned code model writes the joints over them; up to 10 parts. 118 stars, no licence file.

- **Success check:** joint axis and position error; eval_utils/joint_eval.py
- **Observations:** multi-view RGB in
- **Actions:** none
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** MuJoCo (MJCF out)
- **Definition files:** segmented parts become oriented boxes; a fine-tuned code model writes joint code over them; data_utils/mjcf_utils.py
- **Assets come from:** scanned set

`data_utils/mjcf_utils.py` and `xml_utils.py` hold the MJCF form; `eval_utils/joint_eval.py` scores axis and position error; `part_segmentation/` fine-tunes SAM.

PartNet-Mobility (research terms).

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Native files* (MJCF). `image.segment` for parts, `image.geometry` and `real2sim.reconstruct` for shape, joints written by the model, sweep by `physics.control`.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/real2code/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Joint axis and origin error on 50 Infinigen-made objects at the paper's level.

## Sources

- Code: https://github.com/MandiZhao/real2code
- Paper: https://arxiv.org/abs/2406.08474
- Licence of code: none stated
- Licence of assets: PartNet-Mobility (research terms)
- Licence of data: none stated
- Files read: `eval_utils/joint_eval.py (tree)`; `data_utils/mjcf_utils.py (tree)`; `arXiv abstract`

## Not available yet

- No articulated-object maker or joint-error measure.
- No open articulated test set.

What it needs, in one line: Articulated-object maker: parts to joints, limits and MJCF or URDF, with a joint sweep and axis-error check; PartNet-Mobility is research-only: an open articulated set with the same folder manifest is needed

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
