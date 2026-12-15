---
name: partnet-mobility
title: PartNet-Mobility
description: The reference set of articulated household objects from the SAPIEN paper: 2,346 objects in 46 categories (recalled, not re-read).
aliases: articulated object set, partnet mobility
systems: rigid-bodies-and-contact, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: SAPIEN engine MIT-style (repo reports NOASSERTION) (code); research and non-commercial terms on the SAPIEN site, ShapeNet-derived meshes (assets); same (data)
---
# PartNet-Mobility

## What it measures

The reference set of articulated household objects from the SAPIEN paper: 2,346 objects in 46 categories (recalled, not re-read). Every articulated generator here retrieves from it or is scored on it.

- **Success check:** none; it is the reference set the generators retrieve from and are scored on
- **Observations:** none
- **Actions:** none
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** any URDF loader
- **Objects:** 2346
- **Definition files:** one folder an object: mobility.urdf, textured part meshes, semantics.txt, mobility_v2.json
- **Assets come from:** scanned set

A folder an object: `mobility.urdf`, textured part meshes, `semantics.txt` naming each link and joint type, `mobility_v2.json` with joint axes and limits, and bounding boxes. Loaders: SAPIEN, PyBullet, and converters to MJCF.

ShapeNet-derived meshes annotated by hand. Terms on the SAPIEN site are for research and non-commercial use, behind a login.

## Build it in Render Box

Verdict: **blocked**. blocked (by the asset licence); an open equivalent set is reachable with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent assets*, not copies. (1) For each category, a procedural generator (Infinigen-Articulated covers 18) or a `cad.build` program writes parts. (2) Joints written as MJCF. (3) `mesh.collision` and `physics.run` check them. (4) A manifest mirrors `semantics.txt` and `mobility_v2.json` so loaders written for the original read ours.

### As a task an agent is given

**Asked.** For each category in `visible/categories.json`, make k articulated instances a robot can use, with no file carried from the original (research-only licence).

**Package.** As the Infinigen card, a category a folder; `objects.json` records `made: cad.build | blender` and the run.

**Verifier.** As the Infinigen card, plus coverage: every category present, joint types match the category's hidden table.

**Calls today.** As the Infinigen card.

**Their prompt or guide.** none (a dataset).

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/partnet-mobility/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

For the 46 categories, make 20 objects each; a ManiSkill or SAPIEN loader must open the folders unchanged, and joint counts and types per category must match the original's distribution.

### Prove it, step by step

1. What can be proved today is the geometry and the files: `physics.run` with `measures` penetration, energy, limits and speed on every scene you made, and the package's own verifier scoring the empty submission 0 and its oracle 1 (`render ale lint` after `render ale export`).
2. Equivalence with the original cannot be claimed: its engine or assets are licence-gated, so nothing of the original may be loaded or copied. Say so in the task's notes.

## Sources

- Code: https://github.com/haosulab/SAPIEN
- Paper: https://arxiv.org/abs/2003.08515
- Licence of code: SAPIEN engine MIT-style (repo reports NOASSERTION)
- Licence of assets: research and non-commercial terms on the SAPIEN site, ShapeNet-derived meshes
- Licence of data: same
- Files read: `paper only`

## Not available yet

- The assets are research-only and cannot ship in a commercial harness.
- No articulated-object maker.
- No exporter to the `mobility.urdf` folder layout.

What it needs, in one line: PartNet-Mobility is research-only: an open articulated set with the same folder manifest is needed; Articulated-object maker: parts to joints, limits and MJCF or URDF, with a joint sweep and axis-error check

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
