---
name: tactile-gym
title: Tactile Gym 2.0
description: Five sim-to-real tactile tasks (RA-L 2022): edge follow, surface follow, object roll, object push, object balance, with TacTip, DIGIT or DigiTac sensors on UR5, MG400 or Franka arms.
aliases: tactile RL sim-to-real, tactile gym
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: GPL-3.0 (code); TacTip/DIGIT/DigiTac sensor meshes, simple objects (assets); none (data)
---
# Tactile Gym 2.0

## What it measures

Five sim-to-real tactile tasks (RA-L 2022): edge follow, surface follow, object roll, object push, object balance, with TacTip, DIGIT or DigiTac sensors on UR5, MG400 or Franka arms.

- **Tasks:** 5
- **Success check:** pose error to edge/surface/goal, tactile_gym/rl_envs/**/*_env.py
- **Observations:** tactile depth image
- **Actions:** ee velocity
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** PyBullet
- **Robots:** UR5, Dobot MG400, Franka
- **Definition files:** tactile_gym/rl_envs/{exploration,nonprehensile_manipulation}/*
- **Assets come from:** hand-made

`tactile_gym/rl_envs/base_tactile_env.py` and one class a task (`exploration/edge_follow/edge_follow_env.py`). The tactile image is a depth render of the object penetrating a rigid sensor tip; reward is pose error to the edge, surface or goal.

Sensor meshes and simple objects in the repository; code GPL-3.0.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Write the MJCF scene in a `sandbox.run` script (robot from the carried robosuite assets or an open Menagerie model), make each object with `cad.build` or Blender and its hulls with `mesh.collision`, prove it settles with `physics.run` and `physics.measure`, drive it with `physics.control`, put the success predicate in `hidden/verify.py`, fork the world for each reset (`world_branch`), then `world_export` and `render ale export`. The tactile observation would be a depth frame from a camera inside the fingertip (`physics.control` frames give depth), clipped to the gel depth: the same trick the original uses.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/tactile-gym/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Train or script edge following and compare mean pose error over 100 episodes.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/ac-93/tactile_gym
- Paper: arxiv:2207.10763
- Licence of code: GPL-3.0
- Licence of assets: TacTip/DIGIT/DigiTac sensor meshes, simple objects
- Licence of data: none
- Files read: `README`; `LICENSE`

## Not available yet

- No tactile sensor model: elastomer deformation and optical tactile image (engine, effort M; TACTO-style depth rendering, Taxim, FOTS over MuJoCo touch grids).
- No controller layer: operational-space, impedance or mocap end-effector control (engine, effort S; mink (in the image), robosuite controllers).
- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).

What it needs, in one line: No tactile sensor model: elastomer deformation and optical tactile image; No controller layer: operational-space, impedance or mocap end-effector control

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
32. Tactile sensing: contact-patch readings from MuJoCo touch grids as an observation key (operation, effort M)
