---
name: omni-epic
title: OMNI-EPIC
description: Open-ended generation: one model proposes the next interesting task, another writes the whole environment as code, an agent trains on it, and a success detector decides.
aliases: omni epic
systems: rigid-bodies-and-contact, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: Apache-2.0 (code); primitives made by code (assets); Apache-2.0 (data)
---
# OMNI-EPIC

## What it measures

Open-ended generation: one model proposes the next interesting task, another writes the whole environment as code, an agent trains on it, and a success detector decides. 85 stars, Apache-2.0, ICLR 2025.

- **Success check:** a model-written get_success() in each environment, plus a vision-model success detector
- **Observations:** state and RGB
- **Actions:** joint or velocity commands
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** PyBullet
- **Robots:** R2D2, Ant, Humanoid
- **Definition files:** one Python class per environment subclassing omni_epic/envs/base.py with reset, step, get_reward, get_terminated, get_success
- **Assets come from:** procedural

One Python class per environment on `omni_epic/envs/base.py` with `reset`, `step`, `get_reward`, `get_terminated`, `get_success`, built from PyBullet primitives around a robot (`omni_epic/robots/`: R2D2, ant, humanoid). `configs/omni_epic.yaml` sets the loop.

Boxes, spheres and planes made in code.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks.* The same class shape over MJCF primitives; `get_success` becomes the hidden verifier.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/omni-epic/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Twenty generated environments run 1,000 random steps without divergence and their success functions are reachable by a scripted solution.

## Sources

- Code: https://github.com/maxencefaldor/omni-epic
- Paper: https://arxiv.org/abs/2405.15568
- Licence of code: Apache-2.0
- Licence of assets: primitives made by code
- Licence of data: Apache-2.0
- Files read: `omni_epic/envs/base.py (tree)`; `configs/omni_epic.yaml (tree)`; `arXiv abstract`

## Not available yet

- No environment object.
- No trainer.

What it needs, in one line: Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world; GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
