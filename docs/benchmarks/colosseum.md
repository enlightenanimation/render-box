---
name: colosseum
title: THE COLOSSEUM
description: A generalisation benchmark: 20 RLBench tasks, each perturbed along 14 axes (object colour, texture and size; receiver colour, texture and size; table colour and texture; light colour; distractor object; background texture; camera pose; plus
aliases: colosseum, generalisation perturbations
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: no licence file (inherits RLBench terms in practice) (code); RLBench .ttm + added textures and distractor models (assets); generated (data)
---
# THE COLOSSEUM

## What it measures

A generalisation benchmark: 20 RLBench tasks, each perturbed along 14 axes (object colour, texture and size; receiver colour, texture and size; table colour and texture; light colour; distractor object; background texture; camera pose; plus mass and friction), about 20,000 instances (2024; 161 stars; no licence file; a real-world twin for four tasks).

- **Tasks:** 20
- **Success check:** RLBench conditions
- **Observations:** RLBench cameras
- **Actions:** RLBench modes
- **Language instructions:** yes
- **Demonstrations:** generated

## Environment

- **Engine:** CoppeliaSim via PyRep (RLBench)
- **Scenes:** RLBench table
- **Objects:** RLBench + distractors
- **Robots:** Franka Panda
- **Definition files:** 20 RLBench tasks (colosseum/rlbench/tasks, task_ttms) x 14 perturbation factors (colosseum/variations/*.py: object colour/texture/size/mass/friction, table, light, camera, distractor, background) configured by colosseum/assets/configs/*.yaml + json
- **Assets come from:** hand-made

`colosseum/rlbench/tasks/*.py` and `task_ttms/*.ttm` (RLBench form), `colosseum/variations/*.py` (one class per factor: `object_size.py`, `object_mass.py`, `table_texture.py` ...), and a YAML plus JSON per task in `colosseum/assets/configs/` and `assets/json/` listing which factors apply and their ranges.

## Build it in Render Box

Verdict: **with small additions**. with small additions (after the RLBench rebuild).

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*. The benchmark is a perturbation scheme more than a scene set, and every factor is a parameter of an MJCF world: geom size, mass, friction, material, light, camera. Each perturbed instance is a fork; `material.synth` supplies textures; `physics.run` re-checks stability after size and mass changes. The factor YAML can be reused as the fork plan.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/colosseum/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

After the RLBench rebuild: one policy's success drop a factor, ranked across the 14 factors, against the paper's ranking (Spearman above 0.7).

## Sources

- Code: https://github.com/robot-colosseum/robot-colosseum
- Paper: arxiv.org/abs/2402.08191
- Licence of code: no licence file (inherits RLBench terms in practice)
- Licence of assets: RLBench .ttm + added textures and distractor models
- Licence of data: generated
- Files read: `colosseum/variations/object_size.py`; `colosseum/rlbench/tasks`

## Not available yet

- The 20 base tasks rebuilt on MuJoCo (see `rlbench.md`).
- CoppeliaSim and RLBench licences bar the native form.

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
31. Equivalent task packs for CoppeliaSim suites (RLBench's 100 tasks with variations and waypoints) on MuJoCo (exporter, effort L)
