---
name: vima-bench
title: VIMA-Bench
description: 17 task templates driven by multimodal prompts (text mixed with object pictures), with four levels of generalisation and 650,000 scripted trajectories (NVIDIA and Stanford, 2022; MIT; 332 stars).
aliases: multimodal prompts, vima bench
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); in repo (Ravens assets + Google Scanned Objects subset) (assets); 650K scripted trajectories, CC BY 4.0 (data)
---
# VIMA-Bench

## What it measures

17 task templates driven by multimodal prompts (text mixed with object pictures), with four levels of generalisation and 650,000 scripted trajectories (NVIDIA and Stanford, 2022; MIT; 332 stars). PyBullet, on the Ravens tabletop with a UR5 and suction or spatula.

- **Tasks:** 17
- **Success check:** per-task check_success on object poses / goal sequence (vima_bench/tasks/task_suite/**)
- **Observations:** front + top RGB, segmentation
- **Actions:** pick-and-place pose primitives
- **Language instructions:** yes
- **Demonstrations:** 650K scripted

## Environment

- **Engine:** PyBullet (Ravens)
- **Scenes:** 1 tabletop
- **Objects:** 29 shapes x 17 textures
- **Robots:** UR5 with suction or spatula
- **Definition files:** task classes in vima_bench/tasks/task_suite/<category>/*.py with multimodal prompt templates; object and texture pools in tasks/components; partition_files for 4 generalisation levels
- **Assets come from:** hand-made + scanned

Task classes in `vima_bench/tasks/task_suite/<category>/*.py`, object and texture pools in `vima_bench/tasks/components/`, split definitions in `vima_bench/tasks/partition_files/`, assets (URDF templates) in `vima_bench/tasks/assets/`, oracle in `scripts/oracle/`.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*. Objects are 29 simple shapes with 17 textures: `cad.build` and `material.synth` make these and any number more. Actions are pick and place poses, so a small primitive over `physics.control` (move, hold by a MuJoCo adhesion actuator, which is a `ctrl` value, move, release; a weld switch is not settable today) stands in for suction. Prompt pictures of objects come from Blender renders. Success tests are pose relations.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/vima-bench/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Oracle on 100 seeds a task template: success at or above 95% as in the original; prompt pictures checked by eye on a sheet.

## Sources

- Code: https://github.com/vimalabs/VIMABench
- Paper: arxiv.org/abs/2210.03094
- Licence of code: MIT
- Licence of assets: in repo (Ravens assets + Google Scanned Objects subset)
- Licence of data: 650K scripted trajectories, CC BY 4.0
- Files read: `vima_bench/tasks/task_suite`; `vima_bench/tasks/partition_files`

## Not available yet

- A suction primitive on MuJoCo.
- PyBullet is not run; URDF templates would be needed for native loading.

What it needs, in one line: Suction pick-and-place primitive on MuJoCo

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
