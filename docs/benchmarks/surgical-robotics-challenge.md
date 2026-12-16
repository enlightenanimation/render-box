---
name: surgical-robotics-challenge
title: AccelNet Surgical Robotics Challenge
description: A suturing challenge (2021 onward, JHU and WPI): two dVRK arms and an endoscope drive a curved needle with thread through a tissue phantom, in AMBF over Bullet, with ROS topics as the interface.
aliases: surgical robotics challenge, surgical suturing
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: no SPDX licence detected by GitHub (none) (code); phantom, needle, thread ADF yaml (assets); none (data)
---
# AccelNet Surgical Robotics Challenge

## What it measures

A suturing challenge (2021 onward, JHU and WPI): two dVRK arms and an endoscope drive a curved needle with thread through a tissue phantom, in AMBF over Bullet, with ROS topics as the interface.

- **Tasks:** 3
- **Success check:** evaluation scripts on needle pose/insertion-exit error
- **Observations:** stereo RGB, depth, state (ROS)
- **Actions:** joint/cartesian
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** AMBF (Bullet soft/rigid)
- **Robots:** dVRK PSM x2 + ECM
- **Definition files:** ADF/*.yaml (world, bodies) + scripts/surgical_robotics_challenge/
- **Assets come from:** hand-made

AMBF description files `ADF/*.yaml` (world, phantom, needle, thread as a soft body, arms) and evaluation scripts under `scripts/surgical_robotics_challenge/` that compare needle pose with entry and exit targets.

Models in the repository; code MIT-style (no SPDX match).

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Needle grasp, insertion path and exit pose can be rebuilt rigidly in MuJoCo with a cable for the thread; tissue deformation is lost.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/surgical-robotics-challenge/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Replay the challenge's scripted needle trajectory and compare entry and exit error.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/surgical-robotics-ai/surgical_robotics_challenge
- Paper: arxiv:2109.14739
- Licence of code: no SPDX licence detected by GitHub (none)
- Licence of assets: phantom, needle, thread ADF yaml
- Licence of data: none
- Files read: `README`; `(root listing)`

## Not available yet

- No FEM soft tissue with cutting, grasping and suture thread (engine, effort L; SOFA (LGPL-2.1)).
- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).

What it needs, in one line: No FEM soft tissue with cutting, grasping and suture thread; No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
