---
name: embodied-playground
title: Embodied Playground
description: 410 task environments for long-horizon agentic robotics (basic manipulation, sequential puzzles, household activities), with a 100-task selection.
aliases: 
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: mixed; LICENSING.md (code); CC-BY-4.0 for its own, third-party noted (assets); not read (data)
---
# Embodied Playground

## What it measures

410 task environments for long-horizon agentic robotics (basic manipulation, sequential puzzles, household activities), with a 100-task selection. On ManiSkill and Isaac Lab.

- **Tasks:** 410
- **Success check:** per-environment checks
- **Observations:** images and state
- **Actions:** agent commands
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** ManiSkill (SAPIEN) and Isaac Lab
- **Definition files:** env/maniskill_lgd/agentbench_maniskill/ runtime and task packs
- **Assets come from:** hand-made

`env/maniskill_lgd/agentbench_maniskill/` holds the runtime (`runtime.py`, `assets.py`) and task packs; `LICENSING.md` separates its CC-BY-4.0 material from third-party parts.

ManiSkill assets and its own.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks*: puzzles and manipulation as MJCF with predicates.

## Checks

Ten puzzle tasks rebuilt; scripted solutions pass on 20 seeds.

## Sources

- Code: https://github.com/Winniechen2002/Embodied-Playground
- Paper: https://arxiv.org/abs/2610.27039
- Licence of code: mixed; LICENSING.md
- Licence of assets: CC-BY-4.0 for its own, third-party noted
- Licence of data: not read
- Files read: `LICENSING.md (tree)`; `env/maniskill_lgd/agentbench_maniskill/runtime.py (tree)`; `arXiv abstract`

## Not available yet

- No ManiSkill exporter (the gap).
- No environment object.

What it needs, in one line: Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
21. ManiSkill exporter: generated BaseEnv (_load_scene, _initialize_episode, evaluate) with register_env from the package (exporter, effort M)
