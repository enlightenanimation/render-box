---
name: tacsl
title: TacSL (Isaac Lab tactile)
description: NVIDIA's GPU visuo-tactile simulation (T-RO 2025): tactile RGB images and contact force fields for GelSight-type sensors at hundreds of frames a second, with insertion tasks and sim-to-real transfer.
aliases: tacsl, visuo-tactile GPU sim
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: no SPDX licence detected by GitHub (NOASSERTION) (code); Factory/IndustReal assets (NVIDIA) (assets); none (data)
---
# TacSL (Isaac Lab tactile)

## What it measures

NVIDIA's GPU visuo-tactile simulation (T-RO 2025): tactile RGB images and contact force fields for GelSight-type sensors at hundreds of frames a second, with insertion tasks and sim-to-real transfer.

- **Tasks:** 3
- **Success check:** peg/nut engagement thresholds
- **Observations:** tactile RGB + force field
- **Actions:** task-space impedance
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Isaac Gym / Isaac Lab (PhysX) licence-gated
- **Robots:** Franka + GelSight R1.5
- **Definition files:** isaacgymenvs/tasks/tacsl/*
- **Assets come from:** hand-made

Task classes under `isaacgymenvs/tasks/tacsl/` building on the Factory assets, with YAML configs for sensor and randomisation.

NVIDIA assets and runtime (NVIDIA licences).

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). As ManiSkill-ViTac: the insertion is MuJoCo, the tactile image needs a sensor model.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/tacsl/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Scripted insertion success on 100 starts with and without the tactile observation.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/isaac-sim/IsaacGymEnvs
- Paper: arxiv:2408.06506
- Licence of code: no SPDX licence detected by GitHub (NOASSERTION)
- Licence of assets: Factory/IndustReal assets (NVIDIA)
- Licence of data: none
- Files read: `README`; `LICENSE.txt`

## Not available yet

- No tactile sensor model: elastomer deformation and optical tactile image (engine, effort M; TACTO-style depth rendering, Taxim, FOTS over MuJoCo touch grids).
- Closed-loop rollouts at scale: physics.batch holds ctrl constant for the whole run (scale, effort M; mujoco.rollout threads, MuJoCo Warp).
- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
32. Tactile sensing: contact-patch readings from MuJoCo touch grids as an observation key (operation, effort M)
