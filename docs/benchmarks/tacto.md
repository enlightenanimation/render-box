---
name: tacto
title: TACTO
description: Not a task suite but the tactile simulator most tactile benchmarks build on (Meta, 2020): renders DIGIT and OmniTact images from PyBullet contact geometry with pyrender.
aliases: tactile simulator
systems: rigid-bodies-and-contact, dexterous-hand
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); DIGIT/OmniTact meshes in repo (assets); none (data)
---
# TACTO

## What it measures

Not a task suite but the tactile simulator most tactile benchmarks build on (Meta, 2020): renders DIGIT and OmniTact images from PyBullet contact geometry with pyrender.

- **Success check:** none (simulator, used by benchmarks)
- **Observations:** tactile RGB + depth
- **Actions:** n/a
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** PyBullet + pyrender
- **Robots:** DIGIT, OmniTact, Allegro+DIGIT
- **Definition files:** tacto/sensor.py + conf yaml per sensor
- **Assets come from:** hand-made

`tacto/sensor.py` and one YAML a sensor (gel mesh, lights, camera); examples attach sensors to an Allegro hand or a gripper.

Sensor meshes in the repository; code MIT.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). The same render-from-contact method can be written over MuJoCo contacts in `sandbox.run` with the image's renderer.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/tacto/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Compare rendered tactile images for ten probe objects against TACTO's by SSIM.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/facebookresearch/tacto
- Paper: arxiv:2012.08456
- Licence of code: MIT
- Licence of assets: DIGIT/OmniTact meshes in repo
- Licence of data: none
- Files read: `README`; `LICENSE`

## Not available yet

- No tactile sensor model: elastomer deformation and optical tactile image (engine, effort M; TACTO-style depth rendering, Taxim, FOTS over MuJoCo touch grids).

What it needs, in one line: No tactile sensor model: elastomer deformation and optical tactile image

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
32. Tactile sensing: contact-patch readings from MuJoCo touch grids as an observation key (operation, effort M)
