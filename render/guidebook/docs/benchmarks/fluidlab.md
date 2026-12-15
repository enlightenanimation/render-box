---
name: fluidlab
title: FluidLab
description: Ten fluid manipulation tasks (ICLR 2023): latte art, ice-cream mixing, pouring, transporting, gathering, circulation and others, on a differentiable multi-material engine (MPM, PBD, Stable Fluids) in Taichi.
aliases: fluids
systems: liquids
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: no SPDX licence detected by GitHub (none) (code); procedural + few meshes (assets); none (data)
---
# FluidLab

## What it measures

Ten fluid manipulation tasks (ICLR 2023): latte art, ice-cream mixing, pouring, transporting, gathering, circulation and others, on a differentiable multi-material engine (MPM, PBD, Stable Fluids) in Taichi.

- **Tasks:** 10
- **Success check:** task loss on particle distribution (e.g. latte art target, pouring) fluidlab/fluidengine/losses
- **Observations:** particle or grid state
- **Actions:** tool 3-6 dof
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Taichi (FluidEngine: MPM/PBD/Stable Fluids, differentiable)
- **Robots:** rigid tools/agents
- **Definition files:** fluidlab/envs/*_env.py + configs yaml
- **Assets come from:** procedural

Task classes in `fluidlab/envs/` with YAML configs: static and dynamic bodies, an agent (tool) and a loss over particle distribution or a smoke field against a target.

Procedural plus a few tool meshes. No licence GitHub recognises.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Only the task statement and a particle-distribution verifier can be written today.

## Checks

Optimise the tool trajectory with the paper's method on three tasks and compare final loss.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/zhouxian/FluidLab
- Paper: arxiv:2303.02346
- Licence of code: no SPDX licence detected by GitHub (none)
- Licence of assets: procedural + few meshes
- Licence of data: none
- Files read: `README`; `(root listing)`

## Not available yet

- particles.batch takes no caller scene and has no coupling to a robot: pouring, scooping, plasticine (engine, effort L; Newton MPM, Genesis, Taichi MPM).

What it needs, in one line: particles.batch takes no caller scene and has no coupling to a robot: pouring, scooping, plasticine

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
