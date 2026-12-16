# Pick a code modelling construction per part

Method · `method:pick-a-code-modelling-construction-per-part`

A table matching each part's shape need to one bpy construction: skin over joint chains, lofted sections, lathed profiles, extruded outlines, bevelled curves, solidified grids, booleans, arrays, shrinkwrapped low cages, decimated LODs.

- Source: https://github.com/majidmanzarpour/blender-game-skills/blob/f5a1a73aad4a75911185df76dcafd60b1a506c6d/skills/blender-image-to-3d/references/categories.md
- First published 2026-09-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/majidmanzarpour/blender-game-skills)
- Also called: code modelling, loft lathe skin modifier, procedural modeling bpy
- 'code modelling' also names, in rank order: `method:rebuild-a-reference-image-object-as-code-built-threejs-mesh`

## When to use

Writing a 3D asset in bpy from reference images instead of sculpting by hand.

## Decide

Choose the technique per part by its shape class, and derive every constant from a measured dimension in metres.

## Inputs

An asset brief with measured proportions and the category (character, creature, architecture, vehicle, prop, environment).

## Method

Read the category section; for each part pick the construction (organic limbs: skin chain plus subdivision; hard shells: loft stations from side and top views; round parts: lathe; mouldings: extrude; cables: curve tube; panels: grid plus solidify; cut-outs: boolean then bevel; repeats: array); keep moving parts separate per category rules.

## Expected artifact

Part meshes named by convention in LOW and HIGH collections.

## Check

Silhouette IoU against the reference views and validator pass.

## Failure clue

Free-hand magic numbers; organic forms built from boxes; mirrored parts applied before delivery.

## Provenance

https://github.com/majidmanzarpour/blender-game-skills (blender-image-to-3d/references/categories.md)

## Links

- part of [blender-game-skills](../repo/majidmanzarpour--blender-game-skills.md) (`repo:majidmanzarpour/blender-game-skills`): method:pick-a-code-modelling-construction-per-part provenance names 'majidmanzarpour blender game skills'
- uses [blender](../tool/blender.md) (`tool:blender`): method:pick-a-code-modelling-construction-per-part provenance names 'blender'
