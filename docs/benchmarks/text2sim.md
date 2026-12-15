---
name: text2sim
title: Text2Sim
description: An agent pipeline (planner, writers, asset tools, critic) that turns a text request into an editable Genesis simulation; 42 held-out prompts over rigid, articulated, deformable and cloth cases; compact skills distilled from demonstrations g
aliases: 
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: not read (code); generated assets (assets); not read (data)
---
# Text2Sim

## What it measures

An agent pipeline (planner, writers, asset tools, critic) that turns a text request into an editable Genesis simulation; 42 held-out prompts over rigid, articulated, deformable and cloth cases; compact skills distilled from demonstrations guide repair. Abstract only.

- **Tasks:** 42
- **Success check:** automatic physical and visual scorers plus a blinded user study
- **Observations:** rendered video
- **Actions:** none
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** Genesis
- **Definition files:** planner, writers, asset tools and a critic produce an editable Genesis script; Debug Cards as skills
- **Assets come from:** generated

A Genesis Python script per case, with assets generated on the way.

Generated.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent cases* for rigid and articulated prompts: MJCF, `physics.run`, Blender render. Cloth and deformable cases have no coupled engine.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/text2sim/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

The rigid and articulated subset of the 42 prompts, scored by their published scorers.

## Sources

- Code: none found
- Paper: https://arxiv.org/abs/2609.36593
- Licence of code: not read
- Licence of assets: generated assets
- Licence of data: not read
- Files read: `arXiv abstract`

## Not available yet

- No deformable or cloth engine coupled to rigid bodies.
- No physical-quality scorer for an open-ended simulation.

What it needs, in one line: Liquids, powders and cloth coupled to the robot scene (fill, pour, cover, soak, fold)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
