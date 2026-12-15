---
name: vabar
title: VABAR
description: Variational automation: six industrial, medical and infrastructure task classes (tool sorting, tool hanging, gear meshing, syringe packing, cable insertion, cable routing), two levels, 30 seeded instances each, 374 variants.
aliases: 
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: not read (code); ASSET_PROVENANCE.md records each asset (assets); not read (data)
---
# VABAR

## What it measures

Variational automation: six industrial, medical and infrastructure task classes (tool sorting, tool hanging, gear meshing, syringe packing, cable insertion, cable routing), two levels, 30 seeded instances each, 374 variants. Runs on Newton through RoboSimStudio; every task ships a scripted solution and reference Graph-as-Policy graphs.

- **Tasks:** 374
- **Success check:** goal clauses scored one by one per task
- **Observations:** camera images and state
- **Actions:** Graph-as-Policy graphs or code over a skill library
- **Language instructions:** yes
- **Demonstrations:** a scripted solution and reference graphs per task

## Environment

- **Engine:** Newton through RoboSimStudio; Isaac Lab Arena variant in repo
- **Robots:** two arms
- **Definition files:** benchmark/vabar_v1.json and per-suite manifests; six task classes, two levels, 30 seeded instances each
- **Assets come from:** hand-made

`benchmark/vabar_v1.json` and per-suite manifests (`benchmark/cable_tasks/dataset/manifest.json`); goals are clauses scored one by one; `ASSET_PROVENANCE.md` records each asset.

Recorded per asset.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks* for the rigid classes (sorting, hanging, gear meshing, syringe packing): `cad.build` tools and gears, seeded instances as forks, clause checks in `physics.measure`. Cables need a deformable engine; MuJoCo's own cable and flex elements are a possible route, unverified.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/vabar/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Gear meshing and tool hanging rebuilt; the scripted routine passes all 30 seeds per level.

## Sources

- Code: https://github.com/BerkeleyAutomation/VABAR
- Paper: https://arxiv.org/abs/2611.06881
- Licence of code: not read
- Licence of assets: ASSET_PROVENANCE.md records each asset
- Licence of data: not read
- Files read: `README.md`; `benchmark/vabar_v1.json (tree)`; `ASSET_PROVENANCE.md (tree)`; `arXiv abstract`

## Not available yet

- No cable or deformable physics verified in the ops.
- No clause-by-clause goal form in the export.
- Newton is not an engine here.

What it needs, in one line: Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation; Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
