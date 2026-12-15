---
name: libero-plus
title: LIBERO-Plus
description: Three 2025 benchmarks that keep LIBERO's format and change the conditions, after policies passed 95% on the original. - LIBERO-Plus (sylvestf/LIBERO-plus, 511 stars, no licence file): 10,030 task variants along seven axes: camera view, robo
aliases: libero plus
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: no licence file (code); LIBERO + new textures/objects (assets); HF (data)
---
# LIBERO-Plus

## What it measures

Three 2025 benchmarks that keep LIBERO's format and change the conditions, after policies passed 95% on the original.
- LIBERO-Plus (`sylvestf/LIBERO-plus`, 511 stars, no licence file): 10,030 task variants along seven axes: camera view, robot start state, language, light, background, sensor noise, object layout.
- LIBERO-PRO (`Zxy-MLlab/LIBERO-PRO`, MIT, 377 stars): object, position, instruction and environment swaps on the four suites; reported scores fall to near zero.
- VLA-Arena (`PKU-Alignment/VLA-Arena`, Apache-2.0, 224 stars): about 170 tasks in suites for safety (cost constraints in the BDDL), distractors, extrapolation and long horizon: `vla_arena/vla_arena/bddl_files/<suite>/*.bddl`.

- **Tasks:** 10030
- **Success check:** LIBERO BDDL
- **Observations:** LIBERO
- **Actions:** LIBERO
- **Language instructions:** yes
- **Demonstrations:** 20K generalised trajectories

## Environment

- **Engine:** MuJoCo (LIBERO)
- **Scenes:** LIBERO
- **Objects:** LIBERO + added
- **Robots:** Franka
- **Definition files:** 7 perturbation dimensions (camera, robot init, language, light, background, noise, layout) as generated BDDL/init variants
- **Assets come from:** LIBERO

Exactly as LIBERO: a BDDL file, saved start states, objects as MJCF classes, and a suite map (`libero/libero/benchmark/libero_suite_task_map.py`). The variants are generated files.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*. This family is the argument for a LIBERO exporter: each variant is a fork of a world with one thing changed, which is what hidden instances already are. A camera move, a light change (`real2sim.fit_light` in reverse: set powers), a new texture (`material.synth`), a paraphrased instruction, a shifted region in the BDDL: each is one edit and one `physics.run` check.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/libero-plus/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Apply ten sampled perturbations of each axis to one LIBERO task in both pipelines and compare rendered frames (measure.visual) and the start-state arrays.

## Sources

- Code: https://github.com/sylvestf/LIBERO-plus
- Paper: arxiv.org/abs/2510.13626
- Licence of code: no licence file
- Licence of assets: LIBERO + new textures/objects
- Licence of data: HF
- Files read: `libero/libero/benchmark/libero_suite_task_map.py`; `benchmark_scripts/render_single_task.py`

## Not available yet

The same as `libero.md`: a harness image with LIBERO to write start states and prove loading; a BDDL and object-class exporter.

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
9. LIBERO exporter: .bddl from task, reset regions and predicate; .pruned_init from episodes.npz; object and fixture class ... (exporter, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
