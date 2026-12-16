---
name: physcene
title: PhyScene
description: A diffusion model that lays out rooms with articulated furniture, guided at sampling time by collision, layout and reachability terms.
aliases: physically interactable scene synthesis
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: none stated (code); 3D-FRONT and 3D-FUTURE (non-commercial terms), GAPartNet articulated parts (assets); none stated (data)
---
# PhyScene

## What it measures

A diffusion model that lays out rooms with articulated furniture, guided at sampling time by collision, layout and reachability terms. 216 stars, no licence file, CVPR 2024 highlight. Not a language-model system; the physics-guided baseline for layout.

- **Success check:** guidance terms for collision, room layout and reachability during sampling
- **Observations:** none
- **Actions:** none
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** diffusion model; scenes loaded in Isaac or AI2-THOR-style viewers
- **Definition files:** configs/*.yaml and a trained diffusion checkpoint; output is a furniture layout with articulated replacements
- **Assets come from:** scanned set

`configs/*.yaml` and a trained checkpoint; guidance functions in `configs/optimizer/` (collision and others); `Procthor.md` describes conversion to ProcTHOR floor plans. Output: boxes with classes and poses, then retrieval of meshes, with GAPartNet articulated ones swapped in.

3D-FRONT and 3D-FUTURE (non-commercial terms), GAPartNet.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks.* Skip the model: a language model writes the layout, and the three guidance terms become checks (`physics.run` penetration, a reachability test in `sandbox.run`).

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/physcene/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

SceneEval's collision and accessibility metrics on 100 generated rooms match PhyScene's published figures.

## Sources

- Code: https://github.com/PhyScene/PhyScene
- Paper: https://arxiv.org/abs/2404.09465
- Licence of code: none stated
- Licence of assets: 3D-FRONT and 3D-FUTURE (non-commercial terms), GAPartNet articulated parts
- Licence of data: none stated
- Files read: `configs/optimizer/collision.yaml (tree)`; `Procthor.md (tree)`; `arXiv abstract`

## Not available yet

- No room-scale layout solver.
- 3D-FRONT is non-commercial: no open furniture set with layouts.

What it needs, in one line: Constraint layout solver: the model writes relations (near, facing, on, against wall), a solver writes poses; Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
