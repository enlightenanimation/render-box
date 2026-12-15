---
name: igibson
title: iGibson 1.0/2.0 (BEHAVIOR-100)
description: The PyBullet predecessor of OmniGibson: 100 activities, 15 interactive scenes, 1,217 objects.
aliases: igibson, interactive scenes
systems: bimanual-and-mobile-manipulator, wheeled-and-tracked-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: MIT (code); iGibson dataset: custom non-commercial terms, partly encrypted (BEHAVIOR object set) (assets); as assets (data)
---
# iGibson 1.0/2.0 (BEHAVIOR-100)

## What it measures

The PyBullet predecessor of OmniGibson: 100 activities, 15 interactive scenes, 1,217 objects.

- **Tasks:** 100
- **Success check:** BDDL goal over extended object states (igibson/object_states/*.py: cooked, dirty, soaked, sliced, toggled) in tasks/behavior_task.py
- **Observations:** RGB-D, lidar, segmentation, proprioception
- **Actions:** base velocity + arm joints; action primitives
- **Language instructions:** yes
- **Demonstrations:** 500 VR demos (BEHAVIOR-100)

## Environment

- **Engine:** PyBullet + own renderer
- **Scenes:** 15
- **Objects:** 1,217 models (BEHAVIOR object dataset)
- **Robots:** Fetch, Tiago, BehaviorRobot, Turtlebot, JackRabbot
- **Definition files:** URDF scene file (interactive scenes) + URDF objects + bddl problem files (StanfordVL/bddl-100) + YAML config
- **Assets come from:** hand-made and scanned (Gibson)

- `igibson/object_states/*.py` (cooked, dirty, soaked, sliced), `igibson/tasks/behavior_task.py`, BDDL problems in StanfordVL/bddl-100, URDF scenes.

Dataset terms are non-commercial and partly encrypted; superseded by BEHAVIOR-1K.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **equivalent tasks**.

See the plan of its host suite. Equivalent tasks; its states are thresholded flags and visual particles, so the state layer covers them.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/igibson/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/StanfordVL/iGibson
- Paper: https://arxiv.org/abs/2108.03272
- Licence of code: MIT
- Licence of assets: iGibson dataset: custom non-commercial terms, partly encrypted (BEHAVIOR object set)
- Licence of data: as assets
- Files read: `igibson/object_states/cooked.py`; `igibson/tasks/behavior_task.py`

## Not available yet

- Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules (engine, M; OmniGibson object_states + transition_rules (MIT) as the design to port)
- Goal language compiled to a verifier: BDDL/PDDL with quantifiers, temporal order and dependencies (task language, S; bddl (MIT); unified-planning (Apache-2.0))
- Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement (asset source, M; ProcTHOR generation code (Apache-2.0); Infinigen Indoors (BSD-3-Clause))

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
