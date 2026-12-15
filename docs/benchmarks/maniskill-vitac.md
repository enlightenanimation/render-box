---
name: maniskill-vitac
title: ManiSkill-ViTac Challenge
description: A yearly visuo-tactile challenge (2024, 2025) with peg insertion, lock opening and related contact-rich tasks using a simulated GelSight Mini whose elastomer is FEM under IPC contact.
aliases: maniskill vitac, visuo-tactile insertion
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: Apache-2.0 (code); procedural pegs/keys, GelSight Mini model (assets); none (data)
---
# ManiSkill-ViTac Challenge

## What it measures

A yearly visuo-tactile challenge (2024, 2025) with peg insertion, lock opening and related contact-rich tasks using a simulated GelSight Mini whose elastomer is FEM under IPC contact.

- **Tasks:** 3
- **Success check:** insertion depth/pose thresholds in envs/*.py
- **Observations:** marker flow, RGB tactile
- **Actions:** relative pose
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** SAPIEN + IPC (FEM elastomer)
- **Robots:** free gripper with GelSight Mini
- **Definition files:** envs/{peg_insertion,long_open_lock,...}.py + configs/parameters/*.yaml
- **Assets come from:** procedural

`Track_1/configs/parameters/*.yaml` (peg and hole clearances, noise, elastomer parameters), `Track_1/configs/evaluation/*.yaml` (the fixed test offsets) and environment classes that return marker flow; success is insertion depth and alignment within tolerance in limited steps.

Procedural pegs, holes, keys and locks; sensor model in the repository. Code MIT.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Pegs and holes with clearances are a `cad.build` job; the insertion itself runs in MuJoCo. The marker-flow observation needs an elastomer model.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/maniskill-vitac/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Run the baseline policy's reported success on the fixed evaluation offsets; within 10 points.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/chuanyune/ManiSkill-ViTac2025
- Paper: arxiv:2411.12503
- Licence of code: Apache-2.0
- Licence of assets: procedural pegs/keys, GelSight Mini model
- Licence of data: none
- Files read: `README`; `LICENSE`

## Not available yet

- No tactile sensor model: elastomer deformation and optical tactile image (engine, effort M; TACTO-style depth rendering, Taxim, FOTS over MuJoCo touch grids).
- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).

What it needs, in one line: No tactile sensor model: elastomer deformation and optical tactile image; No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
21. ManiSkill exporter: generated BaseEnv (_load_scene, _initialize_episode, evaluate) with register_env from the package (exporter, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
32. Tactile sensing: contact-patch readings from MuJoCo touch grids as an observation key (operation, effort M)
