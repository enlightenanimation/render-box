---
name: furniturebench
title: FurnitureBench / FurnitureSim
description: Real-world long-horizon assembly of eight 3-D-printed furniture models (lamp, chair, desk, drawer, cabinet, round table, square table, stool) with a Franka, and its simulated twin (KAIST, 2023; MIT; 246 stars; 5,100 real demonstrations).
aliases: furniturebench, real-world assembly + sim
systems: fixed-base-arm-and-gripper, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); 3-D-printable part models in repo (MIT); Isaac Gym is licence-gated (assets); real demos, free (data)
---
# FurnitureBench / FurnitureSim

## What it measures

Real-world long-horizon assembly of eight 3-D-printed furniture models (lamp, chair, desk, drawer, cabinet, round table, square table, stool) with a Franka, and its simulated twin (KAIST, 2023; MIT; 246 stars; 5,100 real demonstrations). The simulator is Isaac Gym, which is licence-gated and no longer developed.

- **Tasks:** 8
- **Success check:** relative pose between assembled part pairs within tolerance; phase score counts assembled pairs (furniture/parts/*.py, furniture.py)
- **Observations:** wrist + front RGB, proprio, part poses
- **Actions:** 8-D end-effector delta (quat) + gripper
- **Language instructions:** no
- **Demonstrations:** 5,100 real teleop demos (219 h)

## Environment

- **Engine:** real robot + Isaac Gym (FurnitureSim)
- **Scenes:** 1 table with AprilTag layout
- **Objects:** 8 furniture, ~35 parts
- **Robots:** Franka Panda
- **Definition files:** furniture_bench/furniture/parts/*.py (per part: asset file, reset pose, assembly relative pose), furniture_bench/assets/furniture/urdf, envs/furniture_sim_env.py
- **Assets come from:** hand-made CAD

`furniture_bench/furniture/parts/*.py` (a class per part: model file, reset pose, the relative pose to its mate that counts as assembled), `furniture_bench/assets/furniture/` (URDF and meshes), `furniture_bench/envs/furniture_sim_env.py`. Success is graded by phase: how many part pairs are within tolerance of their assembled relative pose.

CAD made for printing, in the repository under MIT. This is the family's cleanest match to `cad.build`.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks* on MuJoCo.
1. `cad.build` the parts with real threads or pegs and their printing tolerances; `mesh.collision` with fine convex pieces at the mating faces.
2. MJCF with a Menagerie Franka; `physics.run` to check that parts insert and screw without exploding.
3. Verifier: relative pose of each pair within tolerance; phase score.
4. The same CAD exports STL for printing, so a simulated task has a real twin.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/furniturebench/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Scripted assembly of one_leg and lamp, 50 seeds: phase score distribution compared with FurnitureSim's scripted result; a real print of the same CAD assembled once by hand as a fit check.

## Sources

- Code: https://github.com/clvrai/furniture-bench
- Paper: arxiv.org/abs/2305.12821
- Licence of code: MIT
- Licence of assets: 3-D-printable part models in repo (MIT); Isaac Gym is licence-gated
- Licence of data: real demos, free
- Files read: `furniture_bench/furniture/parts`; `furniture_bench/assets/furniture`

## Not available yet

- Screw and tight-insertion contact is the hard part in any engine; MuJoCo needs careful collision pieces or signed-distance collision.
- Isaac Gym is not run; native loading is closed.

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
