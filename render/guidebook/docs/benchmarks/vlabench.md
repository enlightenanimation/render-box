---
name: vlabench
title: VLABench
description: 100 language-conditioned task categories with common-sense and long-horizon reasoning, 2,000+ objects (Fudan OpenMOSS, 2024; MIT; 482 stars).
aliases: language-conditioned long-horizon
systems: fixed-base-arm-and-gripper, bimanual-and-mobile-manipulator, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); downloaded by script; Objaverse + generated + hand-made; 2,000+ objects, mixed terms (assets); HF, stated research use (data)
---
# VLABench

## What it measures

100 language-conditioned task categories with common-sense and long-horizon reasoning, 2,000+ objects (Fudan OpenMOSS, 2024; MIT; 482 stars). 60 primitive and 40 composite tasks; evaluation tracks for unseen objects, language, and vision-language models. MuJoCo through dm_control's composer.

- **Tasks:** 100
- **Success check:** condition objects (contain, on, press, order...) in VLABench/tasks/condition.py built from the task config
- **Observations:** multi-view RGB-D, point cloud
- **Actions:** end-effector pose
- **Language instructions:** yes
- **Demonstrations:** scripted skill-library trajectories, RLDS/LeRobot

## Environment

- **Engine:** MuJoCo (dm_control composer)
- **Scenes:** tabletop scenes from scene_config.json
- **Objects:** 2,000+
- **Robots:** Franka, dual-arm, humanoid options
- **Definition files:** task class + ConfigManager registered in VLABench/tasks/hierarchical_tasks/{primitive,composite}/*.py; config JSONs (configs/task_config.json, scene_config.json, robot_config.json); entities and containers in tasks/components/*.py as dm_control composer entities over MJCF
- **Assets come from:** Objaverse + generated + hand-made

- Config JSON: `VLABench/configs/{task_config,scene_config,robot_config,camera_config}.json` and `task_related/*.json`.
- A task class and a config manager per task series in `VLABench/tasks/hierarchical_tasks/{primitive,composite}/*.py`, registered by decorator. The manager fills a config dict: `components` (entities with positions), `instructions`, and `conditions` (for example `contain: {container, entities}`).
- Success: condition classes in `VLABench/tasks/condition.py`.
- Entities and containers are composer entities over MJCF: `tasks/components/{entity,container,scene}.py`.
- Trajectories come from a skill library (`scripts/trajectory_generation.py`).

Downloaded by `scripts/download_assets.py`: Objaverse, generated meshes and hand-made MJCF; mixed terms.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*: entities are MJCF folders named in a config.
1. Object: `cad.build` or Blender, `mesh.collision`, MJCF.
2. Add the entity name to the config and write a config manager (about 40 lines) with instruction and condition.
3. `physics.run` and `physics.measure`; the condition (contain, on, order) is the verifier.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/vlabench/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Replay 50 of its scripted trajectories a task for ten primitive tasks through dm_control and through our stepping: condition verdict equal on all.

## Sources

- Code: https://github.com/OpenMOSS/VLABench
- Paper: arxiv.org/abs/2412.18194
- Licence of code: MIT
- Licence of assets: downloaded by script; Objaverse + generated + hand-made; 2,000+ objects, mixed terms
- Licence of data: HF, stated research use
- Files read: `VLABench/tasks/hierarchical_tasks/primitive/select_fruit_series.py`; `VLABench/tasks/condition.py`; `VLABench/configs/task_config.json`

## Not available yet

- dm_control and VLABench in a harness image.
- Open-licence stand-ins for its object pool at the thousands scale.

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
