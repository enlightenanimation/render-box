---
name: gen2sim
title: Gen2Sim
description: Generative models make the assets, task descriptions, decompositions and rewards for robot skill learning on Isaac Gym.
aliases: generated assets + tasks + rewards
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: none stated (code); image-to-3D generated assets; PartNet-Mobility for articulated (assets); none stated (data)
---
# Gen2Sim

## What it measures

Generative models make the assets, task descriptions, decompositions and rewards for robot skill learning on Isaac Gym. 57 stars, no licence file. Read from the abstract only.

- **Success check:** model-written reward functions per subtask
- **Observations:** state
- **Actions:** RL joint actions
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** Isaac Gym
- **Robots:** Franka Panda
- **Definition files:** generated asset URDF plus task decomposition and reward code
- **Assets come from:** generated

A generated asset (an object image lifted to 3D by image diffusion, with model-estimated mass and friction) as URDF, plus a task decomposition and a reward function per subtask written by a language model. PartNet-Mobility supplies articulated objects.

Generated meshes; PartNet-Mobility (research terms). Isaac Gym is licence-gated.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks.* Assets from `cad.build` or Blender with `mesh.collision`; physical parameters proposed by the model and checked by `physics.fit` where footage exists; rewards as code over `physics.control` observations.

## Checks

Ten generated tabletop tasks load, settle and give increasing reward under a scripted solution.

## Sources

- Code: https://github.com/pushkalkatara/Gen2Sim
- Paper: https://arxiv.org/abs/2310.18308
- Licence of code: none stated
- Licence of assets: image-to-3D generated assets; PartNet-Mobility for articulated
- Licence of data: none stated
- Files read: `README (not opened)`; `arXiv abstract`

## Not available yet

- No trainer for model-written rewards.
- No articulated-object maker.
- No image-to-3D generator in the open ops.

What it needs, in one line: GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU; Articulated-object maker: parts to joints, limits and MJCF or URDF, with a joint sweep and axis-error check

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
