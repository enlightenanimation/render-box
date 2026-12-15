# Render stills, compare with references and correct per part

Method · `method:render-stills-compare-with-references-and-correct-per-part`

Build a model as separately named parts in a script, render stills from the reference views, compare and fix the differing parts before animating.

- Source: https://github.com/Nyxera0x/blueprint/blob/2d3463e42de902bef64157fdfb0dc1d09790b740/SKILL.md
- Status: proposed
- First published 2026-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/Nyxera0x/blueprint)
- Also called: blueprint skill, reference match loop, render compare correct loop

## When to use

An agent builds 3D geometry from a sketch, plan or reference photos.

## Decide

Correct individual named parts against reference views instead of regenerating the whole scene.

## Inputs

Sketch, plan or reference images with approximate view directions.

## Method

Write a Blender script with one object per part; render stills from matching cameras; compare with references; list differing parts; edit those parts; repeat; then animate assembly.

## Expected artifact

Per-part scene file plus matched comparison stills.

## Check

Side-by-side or overlay of renders and references per view shows parts in matching place and proportion.

## Failure clue

Fixes keep moving other parts: parts are not independent objects.

## Provenance

github.com/Nyxera0x/blueprint; saved reference

## Links

- implements [blueprint](../repo/nyxera0x--blueprint.md) (`repo:nyxera0x/blueprint`): method:render-stills-compare-with-references-and-correct-per-part provenance names 'nyxera0x blueprint'
