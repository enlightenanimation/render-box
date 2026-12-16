---
name: hugsim
title: HUGSIM
description: Photoreal closed-loop driving on 3D Gaussian reconstructions of real drives (2024): the ego car leaves the recorded path, cameras are re-rendered, and aggressive vehicles are inserted.
aliases: driving photoreal closed-loop
systems: road-vehicle-and-driving
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); reconstructed from KITTI-360, Waymo, nuScenes, PandaSet (their licences) (assets); source licences (data)
---
# HUGSIM

## What it measures

Photoreal closed-loop driving on 3D Gaussian reconstructions of real drives (2024): the ego car leaves the recorded path, cameras are re-rendered, and aggressive vehicles are inserted. Scored by HD-Score.

- **Success check:** HD-Score (NC, DAC, TTC, comfort x route completion)
- **Observations:** rendered cameras
- **Actions:** trajectory
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** 3D Gaussian splatting scenes + kinematic sim
- **Robots:** ego vehicle
- **Definition files:** sim/ + scenario yaml; 3DGS scene checkpoints
- **Assets come from:** real2sim reconstruction

A scenario YAML (scene checkpoint, start pose, inserted agents and their behaviour) and Gaussian scene files; a Gymnasium environment renders cameras each step.

Scenes come from KITTI-360, Waymo, nuScenes and PandaSet under their licences; code MIT-style.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). `video.camera_solve` and `splat.train` already make a splat of a filmed street. Missing: rendering it from a moving ego camera each step, and vehicle agents.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/hugsim/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Reconstruct one self-filmed street and check re-rendered views against held-out frames by PSNR before any driving test.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/hyzhou404/HUGSIM
- Paper: arxiv:2412.01718
- Licence of code: MIT
- Licence of assets: reconstructed from KITTI-360, Waymo, nuScenes, PandaSet (their licences)
- Licence of data: source licences
- Files read: `README`; `LICENSE`

## Not available yet

- Splat scenes are not rendered inside the simulation loop as camera observations (engine, effort M; gsplat or Brush render per step composited with MuJoCo).
- No road-scale world: road network, traffic agents and traffic-rule criteria (engine, effort L; MetaDrive (Apache-2.0), esmini, SUMO).
- Environments are recorded real driving logs under non-commercial licences (licence, effort L; ScenarioNet description format filled with generated scenarios).

What it needs, in one line: Splat scenes are not rendered inside the simulation loop as camera observations; No road-scale world: road network, traffic agents and traffic-rule criteria

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
35. Driving: road scenes as OpenDRIVE and OpenSCENARIO need a driving engine and traffic agents (engine, effort L)
