---
name: arnold
title: ARNOLD
description: Eight language-conditioned tasks with continuous goal states, three of them with fluids, on Isaac Sim.
aliases: language-grounded continuous states incl. fluids
systems: bimanual-and-mobile-manipulator, liquids
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: MIT (code); 3D-FRONT scenes (non-commercial research terms) + own objects (assets); with repo (data)
---
# ARNOLD

## What it measures

Eight language-conditioned tasks with continuous goal states, three of them with fluids, on Isaac Sim.

- **Tasks:** 8
- **Success check:** continuous goal state within tolerance held for 2 s (drawer 50% open, cup 75% filled): tasks/base_task.py and per-task checkers
- **Observations:** 5 RGB-D cameras
- **Actions:** end-effector keyframe poses
- **Language instructions:** yes
- **Demonstrations:** 10,080 keyframe demos

## Environment

- **Engine:** Isaac Sim (PhysX 5 with particle fluids)
- **Scenes:** 20
- **Objects:** 40
- **Robots:** Franka
- **Definition files:** npz demos + USD scene + per-task Python class in tasks/*.py
- **Assets come from:** hand-made + 3D-FRONT

- `tasks/base_task.py` and per-task checkers; npz keyframe demonstrations.

3D-FRONT scenes are non-commercial.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine (pour, transfer and fill use particle fluids)

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **equivalent tasks for the five rigid ones (drawer, cabinet, object, bottle pose)**.

See the plan of its host suite. Equivalent tasks for the five rigid ones (drawer, cabinet, object, bottle pose).

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/arnold/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/arnold-benchmark/arnold
- Paper: https://arxiv.org/abs/2304.04321
- Licence of code: MIT
- Licence of assets: 3D-FRONT scenes (non-commercial research terms) + own objects
- Licence of data: with repo
- Files read: `tasks/base_task.py`; `eval.py`

## Not available yet

- Liquids, powders and cloth coupled to the robot scene (fill, pour, cover, soak, fold) (engine, L; Newton (Apache-2.0) or Genesis (Apache-2.0))
- Articulated furniture at home scale (fridge, cabinets, drawers, doors, microwave) with joint and handle annotations (asset source, M; cad.build part trees; MolmoSpaces converted THOR assets; Infinigen articulated generators (BSD-3-Clause))

What it needs, in one line: Liquids, powders and cloth coupled to the robot scene (fill, pour, cover, soak, fold); Articulated furniture at home scale (fridge, cabinets, drawers, doors, microwave) with joint and handle annotations

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
