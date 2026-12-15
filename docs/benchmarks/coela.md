---
name: coela
title: C-WAH / TDW-MAT (CoELA cooperative agents)
description: Two cooperating agents that talk, in VirtualHome and ThreeDWorld.
aliases: coela, multi-agent embodied cooperation
systems: bimanual-and-mobile-manipulator, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, mapping-localisation-and-navigation
licence: none stated (code); VirtualHome and TDW terms (assets); with repo (data)
---
# C-WAH / TDW-MAT (CoELA cooperative agents)

## What it measures

Two cooperating agents that talk, in VirtualHome and ThreeDWorld.

- **Tasks:** C-WAH 5 task types; TDW-MAT 24 episodes
- **Success check:** C-WAH: goal predicate counts on the graph (cwah/envs/*.py); TDW-MAT: fraction of target objects delivered
- **Observations:** scene graph or RGB-D, messages
- **Actions:** high-level skills + natural-language messages
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** VirtualHome (C-WAH) and ThreeDWorld (TDW-MAT)
- **Scenes:** 7 + 6
- **Objects:** inherited
- **Robots:** humanoid, Magnebot/Replicant
- **Definition files:** cwah/dataset/*.json env task sets; TDW-MAT scene and task JSON
- **Assets come from:** hand-made

- `cwah/envs/unity_environment.py`, `cwah/dataset/*.json`.

Multi-agent stepping in one world is a gap of its own.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **equivalent on the VirtualHome graph simulator**.

See the plan of its host suite. Equivalent on the VirtualHome graph simulator; two `physics.control` sessions cannot share one world today.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/UMass-Embodied-AGI/CoELA
- Paper: https://arxiv.org/abs/2307.02485
- Licence of code: none stated
- Licence of assets: VirtualHome and TDW terms
- Licence of data: with repo
- Files read: `cwah/envs/unity_environment.py`; `cwah/dataset/watch_scenes_split.json`

## Not available yet

- Symbolic home exporters: VirtualHome environment graph JSON and TextWorld PDDL game files (format exporter, S; VirtualHome EvolvingGraph (MIT); TextWorld (MIT))
- Animated human avatars inside the simulated home as partners or obstacles (engine, M; human.build + motion.match figures replayed as MuJoCo mocap bodies)
- Discrete skill layer over physics (navigate-to, pick, place, open, toggle) with preconditions, as THOR and PARTNR expose (engine, M; none ready-made; mink IK in sandbox.run plus kinematic attach)

What it needs, in one line: room-scale scenes, navmesh and fast rendering; object-state logic

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
27. Household equivalent on MuJoCo, or ProcTHOR house JSON out using AI2-THOR's asset ids (exporter, effort L)
