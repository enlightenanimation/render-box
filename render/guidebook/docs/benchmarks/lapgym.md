---
name: lapgym
title: LapGym (sofa_env)
description: Twelve laparoscopic training tasks (JMLR 2023, KIT) on SOFA finite elements: tissue retraction, dissection, grasp-lift-touch, rope cutting, rope threading, ligating loop, pick and place, and camera tasks.
aliases: lapgym, surgical soft tissue
systems: rigid-bodies-and-contact, soft-bodies-elastic-solids-and-soft-robots
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); hand-made tissue meshes (assets); none (data)
---
# LapGym (sofa_env)

## What it measures

Twelve laparoscopic training tasks (JMLR 2023, KIT) on SOFA finite elements: tissue retraction, dissection, grasp-lift-touch, rope cutting, rope threading, ligating loop, pick and place, and camera tasks.

- **Tasks:** 12
- **Success check:** task predicates on FEM state (tissue retracted, thread passed)
- **Observations:** RGB, state, point cloud
- **Actions:** instrument pivot dof
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** SOFA (FEM)
- **Robots:** laparoscopic graspers, cautery
- **Definition files:** sofa_env/scenes/<task>/{scene_description.py,<task>_env.py}
- **Assets come from:** hand-made

Each task is a folder `sofa_env/scenes/<task>/` with `scene_description.py` (the SOFA scene graph: meshes, FEM force fields, collision models, instruments) and `<task>_env.py` (reward terms and done conditions read from node states).

Hand-made tissue and instrument meshes in the repository; code MIT; SOFA LGPL.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Rigid instrument reaching can be rebuilt in MuJoCo; cutting, tearing and thread through eyelets cannot.

## Checks

None proposed until a soft-tissue engine exists.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/ScheiklP/sofa_env
- Paper: arxiv:2302.09606
- Licence of code: MIT
- Licence of assets: hand-made tissue meshes
- Licence of data: none
- Files read: `README`; `LICENSE`

## Not available yet

- No FEM soft tissue with cutting, grasping and suture thread (engine, effort L; SOFA (LGPL-2.1)).
- Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation (engine, effort M; MuJoCo flexcomp and cable (in MuJoCo 4.1), Newton VBD).

What it needs, in one line: No FEM soft tissue with cutting, grasping and suture thread; Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
