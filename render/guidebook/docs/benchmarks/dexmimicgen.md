---
name: dexmimicgen
title: DexMimicGen
description: Bimanual and humanoid tasks on robosuite with generated data (NVIDIA and UT Austin, 2024; NVIDIA non-commercial code; 307 stars): nine tasks for two Pandas or a GR1 with dexterous hands, 21,000 demonstrations from 60 human ones.
aliases: bimanual dexterous data generation
systems: fixed-base-arm-and-gripper, dexterous-hand, bimanual-and-mobile-manipulator, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: NVIDIA non-commercial (code); in repo under same (assets); CC BY 4.0 on HF (data)
---
# DexMimicGen

## What it measures

Bimanual and humanoid tasks on robosuite with generated data (NVIDIA and UT Austin, 2024; NVIDIA non-commercial code; 307 stars): nine tasks for two Pandas or a GR1 with dexterous hands, 21,000 demonstrations from 60 human ones. Its sibling `robocasa/robocasa-gr1-tabletop-tasks` (24 tasks, 167 stars) is the simulated benchmark in the GR00T N1 paper.

- **Tasks:** 9
- **Success check:** _check_success per env
- **Observations:** images + proprio
- **Actions:** dual-arm OSC + hand joints
- **Language instructions:** no
- **Demonstrations:** 21K generated from 60 human

## Environment

- **Engine:** MuJoCo (robosuite)
- **Scenes:** robosuite tables
- **Objects:** ~10
- **Robots:** bimanual Panda, GR1 humanoid with dexterous hands
- **Definition files:** dexmimicgen/environments + models/objects/xml_objects.py + models/assets/objects
- **Assets come from:** hand-made

robosuite classes; objects in `dexmimicgen/models/objects/xml_objects.py` over `models/assets/objects/`; the GR1 tasks in `robocasa/environments/tabletop/tabletop*.py`.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

As `robosuite.md` and `robocasa.md`: MJCF objects, a task class, a success method. Menagerie has GR1-class humanoids and dexterous hands.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/dexmimicgen/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Replay 50 generated demonstrations a task from stored states: success verdict equal.

## Sources

- Code: https://github.com/NVlabs/dexmimicgen
- Paper: arxiv.org/abs/2410.24185
- Licence of code: NVIDIA non-commercial
- Licence of assets: in repo under same
- Licence of data: CC BY 4.0 on HF
- Files read: `dexmimicgen/models/objects/xml_objects.py`; `scripts/demo_random_action.py`

## Not available yet

Hand retargeting for demonstrations; the code licence bars commercial reuse of the generator.

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
8. robosuite-family exporter: generated ManipulationEnv subclass over scene.xml, composite-controller config, robomimic ... (exporter, effort M)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
