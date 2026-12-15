---
name: mimicgen
title: MimicGen
description: A data generator and its 12 task families on robosuite (NVIDIA, 2023; NVIDIA non-commercial code licence; datasets CC BY 4.0; 681 stars): from about 200 human demonstrations it produces 50,000+ by cutting each into object-centred segments a
aliases: demo generation
systems: fixed-base-arm-and-gripper, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: NVIDIA licence (non-commercial research) for code (code); repo assets under same; some objects from ShapeNet-style sources (assets); CC BY 4.0 (datasets on HF) (data)
---
# MimicGen

## What it measures

A data generator and its 12 task families on robosuite (NVIDIA, 2023; NVIDIA non-commercial code licence; datasets CC BY 4.0; 681 stars): from about 200 human demonstrations it produces 50,000+ by cutting each into object-centred segments and replaying them at new object poses. Tasks: Stack, StackThree, Square, Threading, Coffee, CoffeePreparation, ThreePieceAssembly, HammerCleanup, MugCleanup, Kitchen, NutAssembly, PickPlace, each with reset ranges D0, D1, D2.

- **Tasks:** 12
- **Success check:** robosuite _check_success in each env
- **Observations:** images + proprio
- **Actions:** OSC pose
- **Language instructions:** no
- **Demonstrations:** 50K+ generated demos from ~200 human ones, HDF5

## Environment

- **Engine:** MuJoCo (robosuite)
- **Scenes:** robosuite arenas
- **Objects:** ~15
- **Robots:** Panda, Sawyer, IIWA, UR5e
- **Definition files:** mimicgen/envs/robosuite/*.py subclass robosuite envs with D0/D1/D2 reset ranges; object-centric subtask signals; generation config JSON in mimicgen/exps/templates/robosuite/
- **Assets come from:** hand-made

`mimicgen/envs/robosuite/*.py` subclass robosuite environments and widen the placement samplers; each exposes object poses and subtask termination signals. Generation configs: `mimicgen/exps/templates/robosuite/<task>.json`. Objects: `mimicgen/models/robosuite/` (42 files).

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files* for the environment (as robosuite), *equivalent* for the method. The method itself is simple enough to restate: transform end-effector segments into a new object frame and track them with `physics.control`; keep the runs whose final state passes the success test.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/mimicgen/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Generate 1,000 trials for Stack and Coffee D0 from 10 source demonstrations: data-generation success rate within 10 points of the paper's table.

## Sources

- Code: https://github.com/NVlabs/mimicgen
- Paper: arxiv.org/abs/2310.17596
- Licence of code: NVIDIA licence (non-commercial research) for code
- Licence of assets: repo assets under same; some objects from ShapeNet-style sources
- Licence of data: CC BY 4.0 (datasets on HF)
- Files read: `mimicgen/envs/robosuite/coffee.py`; `mimicgen/exps/templates/robosuite/coffee.json`

## Not available yet

- The licence bars commercial use of their code, so the generator is rewritten, not reused.
- Source demonstrations and subtask boundaries.
- robosuite in a harness image.

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
8. robosuite-family exporter: generated ManipulationEnv subclass over scene.xml, composite-controller config, robomimic ... (exporter, effort M)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
