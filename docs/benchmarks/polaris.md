---
name: polaris
title: PolaRIS
description: Real-to-sim evaluation for generalist policies (2025): scan a DROID scene with a phone, reconstruct it as Gaussian splats with collision meshes, and score real-data policies in the twin; reports strong correlation with real success on six e
aliases: real-to-sim evaluation from scans
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); splat reconstructions of DROID scenes (assets); sim demos for co-training (data)
---
# PolaRIS

## What it measures

Real-to-sim evaluation for generalist policies (2025): scan a DROID scene with a phone, reconstruct it as Gaussian splats with collision meshes, and score real-data policies in the twin; reports strong correlation with real success on six environments.

- **Tasks:** 6
- **Success check:** scripted predicates per env
- **Observations:** rendered RGB
- **Actions:** joint
- **Language instructions:** yes
- **Demonstrations:** small sim co-training sets

## Environment

- **Engine:** Isaac Lab (licence-gated) + 2D Gaussian splat scenes
- **Robots:** Franka DROID
- **Definition files:** src/polaris/environments + USD/splat assets on HF
- **Assets come from:** real2sim reconstruction

`src/polaris/environments/` holds Isaac Lab environment classes with scripted success predicates; scene assets (splat, USD meshes) are on Hugging Face.

Reconstructed scenes released by the authors; runtime Isaac Lab (NVIDIA licence); code MIT-style.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). The closest match to what Render Box already does: `video.camera_solve`, `image.geometry`, `real2sim.reconstruct`, `real2sim.fit_pose` and `splat.train` make the scene and splats; `mesh.collision` the hulls; MuJoCo the physics. Missing is showing the splat as the policy's camera image each step.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/polaris/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Their own test: rank five public DROID policies in the twin and compare with their real ranking (Pearson and mean maximum rank violation).

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/arhanjain/polaris
- Paper: arxiv:2512.16881
- Licence of code: MIT
- Licence of assets: splat reconstructions of DROID scenes
- Licence of data: sim demos for co-training
- Files read: `README`; `(root listing)`

## Not available yet

- Splat scenes are not rendered inside the simulation loop as camera observations (engine, effort M; gsplat or Brush render per step composited with MuJoCo).
- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).
- Closed-loop rollouts at scale: physics.batch holds ctrl constant for the whole run (scale, effort M; mujoco.rollout threads, MuJoCo Warp).
- No controller layer: operational-space, impedance or mocap end-effector control (engine, effort S; mink (in the image), robosuite controllers).

What it needs, in one line: Splat scenes are not rendered inside the simulation loop as camera observations; No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
