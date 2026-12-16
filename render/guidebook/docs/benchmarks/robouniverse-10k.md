---
name: robouniverse-10k
title: RoboUniverse-10K
description: 10,807 interactive, resettable, verifiable environments built from real videos by an automated real-to-sim and quality pipeline; 500 held-out expert-verified tasks.
aliases: robouniverse 10k
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: not read (code); built from real-world videos; licence not read (assets); not read (data)
---
# RoboUniverse-10K

## What it measures

10,807 interactive, resettable, verifiable environments built from real videos by an automated real-to-sim and quality pipeline; 500 held-out expert-verified tasks. Frontier models reach 85.8%, open models 2.6 to 10.0%. Abstract only; no repository found.

- **Tasks:** 10807
- **Success check:** each environment is resettable and verifiable; 500 held-out expert-verified tasks
- **Observations:** not read
- **Actions:** not read
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** not read
- **Scenes:** 10807
- **Definition files:** automated real-to-sim pipeline with quality assurance
- **Assets come from:** generated

Unknown until released.

Real videos; licence unread.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent pipeline.* `video.camera_solve`, `image.geometry`, `real2sim.reconstruct`, `measure.xray`, `real2sim.fit_pose`, then MJCF and a verifier: Render Box has this chain for one scene at a time.

## Checks

Fifty videos through the chain; the share passing stability and pose checks, compared with their stated yield.

## Sources

- Code: none found
- Paper: https://arxiv.org/abs/2611.31002
- Licence of code: not read
- Licence of assets: built from real-world videos; licence not read
- Licence of data: not read
- Files read: `arXiv abstract`

## Not available yet

- No batch driver to run the real-to-sim chain over thousands of videos.
- No automatic quality gate that accepts or rejects a reconstructed environment.
- No environment object.

What it needs, in one line: Batch driver and quality gate for the real-to-sim chain over many videos; Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
