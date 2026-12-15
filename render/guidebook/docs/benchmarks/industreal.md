---
name: industreal
title: Factory / IndustReal
description: NVIDIA's contact-rich assembly line of work (RSS 2022, 2023): peg insertion, gear meshing and connector mating with tight clearances, trained in simulation with SDF contact and transferred to a real Franka.
aliases: contact-rich assembly sim-to-real, industreal
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: no SPDX licence detected by GitHub (NOASSERTION) (code); NIST-board-style pegs, gears, connectors (CAD published) (assets); none (data)
---
# Factory / IndustReal

## What it measures

NVIDIA's contact-rich assembly line of work (RSS 2022, 2023): peg insertion, gear meshing and connector mating with tight clearances, trained in simulation with SDF contact and transferred to a real Franka.

- **Tasks:** 3
- **Success check:** engagement / insertion depth thresholds
- **Observations:** state (pose est. on real)
- **Actions:** task-space impedance
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Isaac Gym / Isaac Lab (licence-gated), SDF contact
- **Robots:** Franka
- **Definition files:** isaacgymenvs/tasks/industreal/*.py + yaml
- **Assets come from:** hand-made (CAD)

IsaacGymEnvs task classes `isaacgymenvs/tasks/industreal/*.py` with YAML configs (asset sizes, clearances, randomisation ranges, success thresholds on engagement depth); real-robot code in `NVLabs/industreallib`.

CAD of the pegs, gears and boards published; runtime Isaac Gym or Isaac Lab (NVIDIA licence).

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). The parts are exactly what `cad.build` makes, with clearances stated in millimetres and checked in `facts.json`; `mesh.collision` gives hulls, though sub-millimetre fits need primitive or SDF collision instead of hulls. Write the MJCF scene in a `sandbox.run` script (robot from the carried robosuite assets or an open Menagerie model), make each object with `cad.build` or Blender and its hulls with `mesh.collision`, prove it settles with `physics.run` and `physics.measure`, drive it with `physics.control`, put the success predicate in `hidden/verify.py`, fork the world for each reset (`world_branch`), then `world_export` and `render ale export`.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/industreal/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Scripted spiral-search insertion on 100 randomised starts; success within 10 points.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/NVlabs/industreallib
- Paper: arxiv:2305.17110
- Licence of code: no SPDX licence detected by GitHub (NOASSERTION)
- Licence of assets: NIST-board-style pegs, gears, connectors (CAD published)
- Licence of data: none
- Files read: `README`; `LICENSE`

## Not available yet

- No controller layer: operational-space, impedance or mocap end-effector control (engine, effort S; mink (in the image), robosuite controllers).
- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).
- Convex hulls lose sub-millimetre clearances; tight fits need primitive or SDF collision geometry (engine, effort M; MuJoCo SDF plugin, analytic primitives written from CAD dimensions).

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
