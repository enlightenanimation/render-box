---
name: tdw
title: ThreeDWorld (TDW; Transport Challenge, TDW-MAT)
description: A Unity platform with audio, fluids and cloth, used for the Transport Challenge, TDW-MAT and HAZARD.
aliases: multi-modal physical sim, tdw
systems: bimanual-and-mobile-manipulator, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, mapping-localisation-and-navigation
licence: BSD-2-Clause (Python API; the build is a closed binary) (code); model libraries: core set free, full set by licence request for research (assets); n/a (data)
---
# ThreeDWorld (TDW; Transport Challenge, TDW-MAT)

## What it measures

A Unity platform with audio, fluids and cloth, used for the Transport Challenge, TDW-MAT and HAZARD.

- **Tasks:** platform; Transport Challenge, TDW-MAT (24 episodes), HAZARD
- **Success check:** per benchmark, e.g. counted objects inside the goal zone in transport challenge
- **Observations:** RGB-D, id pass, audio (PyImpact/Clatter), transforms
- **Actions:** JSON commands; Magnebot/Replicant API
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Unity (PhysX; Obi for fluids and cloth; Flex earlier)
- **Scenes:** ~15 interior scenes plus procedural floorplans
- **Objects:** ~2,500 models (models_full)
- **Robots:** Magnebot, Replicant humanoid, robots from URDF
- **Definition files:** controller scripts sending JSON commands; librarian records (Python/tdw/librarian/*.py); floorplan add-ons
- **Assets come from:** hand-made + procedural placement

- Controllers send JSON commands; models come from librarian records (`Python/tdw/librarian/`); add-ons in `Python/tdw/add_ons/`.

Python API BSD-2-Clause; full model library by request.

## Build it in Render Box

Verdict: **with small additions**. with small additions for its challenges; fluids and cloth need an engine

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **equivalent tasks for its transport challenges (carry objects to a room)**.

See the plan of its host suite. Equivalent tasks for its transport challenges (carry objects to a room); the platform itself is a closed binary.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/threedworld-mit/tdw
- Paper: https://arxiv.org/abs/2007.04954
- Licence of code: BSD-2-Clause (Python API; the build is a closed binary)
- Licence of assets: model libraries: core set free, full set by licence request for research
- Licence of data: n/a
- Files read: `Python/tdw/add_ons/benchmark.py`; `Python/tdw/add_ons/add_on.py`

## Not available yet

- Liquids, powders and cloth coupled to the robot scene (fill, pour, cover, soak, fold) (engine, L; Newton (Apache-2.0) or Genesis (Apache-2.0))
- Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement (asset source, M; ProcTHOR generation code (Apache-2.0); Infinigen Indoors (BSD-3-Clause))
- Discrete skill layer over physics (navigate-to, pick, place, open, toggle) with preconditions, as THOR and PARTNR expose (engine, M; none ready-made; mink IK in sandbox.run plus kinematic attach)

What it needs, in one line: deformable or fluid solver coupled to the robot in one world

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
