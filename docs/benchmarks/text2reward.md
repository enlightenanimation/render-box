---
name: text2reward
title: Text2Reward
description: The model writes dense shaped reward code from a goal sentence and a compact Pythonic description of the environment; 17 manipulation tasks on ManiSkill2 and Meta-World plus locomotion.
aliases: LLM dense reward code
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: none stated (code); ManiSkill2 and Meta-World assets under their own licences (assets); none stated (data)
---
# Text2Reward

## What it measures

The model writes dense shaped reward code from a goal sentence and a compact Pythonic description of the environment; 17 manipulation tasks on ManiSkill2 and Meta-World plus locomotion. Matches the expert reward on 13 of 17 (recalled). 216 stars, no licence file.

- **Tasks:** 17
- **Success check:** each benchmark's own success flag
- **Observations:** state
- **Actions:** joint or end-effector deltas
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** SAPIEN (ManiSkill2), MuJoCo (Meta-World, Gym locomotion)
- **Robots:** Franka Panda, Sawyer, Hopper, Ant
- **Definition files:** a Pythonic class description of the environment is the prompt; the model returns a dense reward function
- **Assets come from:** hand-made

The prompt is a class sketch of the environment (robot, objects, their attributes); the answer is a reward function patched into the vendored suite (`ManiSkill2/mani_skill2/envs/`). Human feedback can revise it.

ManiSkill2 (SAPIEN, PartNet-Mobility) and Meta-World (MuJoCo) assets.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks* for ManiSkill2, *native* for Meta-World (MJCF). A class sketch generated from the MJCF's named bodies and sensors is the prompt.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/text2reward/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

On five Meta-World tasks a written reward trains to the suite's success flag at the paper's rate.

## Sources

- Code: https://github.com/xlang-ai/text2reward
- Paper: https://arxiv.org/abs/2309.11489
- Licence of code: none stated
- Licence of assets: ManiSkill2 and Meta-World assets under their own licences
- Licence of data: none stated
- Files read: `ManiSkill2/mani_skill2/envs/sapien_env.py (tree)`; `arXiv abstract`

## Not available yet

- No trainer.
- No environment object with named attributes.

What it needs, in one line: GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU; Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
