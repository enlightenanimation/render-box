---
name: cadagentbench
title: CADAgentBench
description: 200 mechanical engineering tasks from real parts and standards: reconstruct a part from drawings, or optimise a structure; a sandbox gives rendering and a solver; an isolated rule-based verifier checks true-scale geometry and unseen load ca
aliases: 
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: not read (code); real industrial parts and standards, perturbed (assets); not read (data)
---
# CADAgentBench

## What it measures

200 mechanical engineering tasks from real parts and standards: reconstruct a part from drawings, or optimise a structure; a sandbox gives rendering and a solver; an isolated rule-based verifier checks true-scale geometry and unseen load cases. Best of 11 agents 75.0%. Abstract only.

- **Tasks:** 200
- **Success check:** an isolated rule-based verifier grades true-scale geometry and unseen load checks
- **Observations:** drawings, standards, 3D renders
- **Actions:** CAD programs
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** CAD kernel with an in-loop structural solver
- **Definition files:** a sandbox per task with rendering and a solver
- **Assets come from:** hand-made

Unknown until released.

Industrial parts and published standards, dimensions perturbed.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks*, close to what exists: `cad.build` makes the part with volume and bounds checks, `measure.mesh_match` scores it against a hidden reference, `render ale export` packs it.

## Checks

Twenty reconstruction tasks: the oracle scores 1, a part 2% out of scale fails.

## Sources

- Code: none found
- Paper: https://arxiv.org/abs/2612.06015
- Licence of code: not read
- Licence of assets: real industrial parts and standards, perturbed
- Licence of data: not read
- Files read: `arXiv abstract`

## Not available yet

- No structural solver beside CAD for load checks.
- No drawing generator (dimensioned 2D views from a part).

What it needs, in one line: Structural solver beside CAD for load, stress and deflection checks

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
