# Fix bad mesh faces in a measure-fix-remeasure loop that never worsens

Method · `method:fix-bad-mesh-faces-in-a-measure-fix-remeasure-loop-that-never-worsens`

Count each defect class (inverted, folded, crossing, sunk, sliver, duplicate faces), apply one fix, measure again, and keep the change only if no count got worse.

- Source: https://github.com/curiocrafter/curiomesh/blob/63266ffb6b76945e1ffa49fa595a5e6529a28bb4/skills/curiomesh-fix-bad-faces/SKILL.md
- First published 2025-08-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/CurioCrafter/CurioMesh)
- Also called: fix bad faces, inverted normals fix, mesh defect repair

## When to use

A retopologised mesh shades wrongly or the report lists face defects.

## Decide

Every fix is accepted only on a strict non-regression of all defect counts.

## Inputs

Mesh, defect counters.

## Method

Measure all defect classes; pick the most severe; apply the targeted fix; re-measure everything; revert if any count rose; repeat until zero or no fix helps; report the before/after table.

## Expected artifact

Repaired mesh and a defect table.

## Check

All defect counts non-increasing per step; final counts reported.

## Failure clue

Fixing folds creates slivers; a pass that looks better is kept although a hidden count rose.

## Provenance

curiocrafter/curiomesh skills/curiomesh-fix-bad-faces/SKILL.md

## Links

- part of [CurioMesh](../repo/curiocrafter--curiomesh.md) (`repo:curiocrafter/curiomesh`): method:fix-bad-mesh-faces-in-a-measure-fix-remeasure-loop-that-never-worsens provenance names 'curiocrafter curiomesh'
- uses [blender](../tool/blender.md) (`tool:blender`): read in curiocrafter/curiomesh at 63266ffb6b76: skills/curiomesh-fix-bad-faces/SKILL.md names 'blender'
