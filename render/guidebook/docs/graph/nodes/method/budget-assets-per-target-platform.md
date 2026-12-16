# Budget assets per target platform

Method · `method:budget-assets-per-target-platform`

Set triangle, material, texture and bone budgets per platform (mobile, Roblox, web, VR, console, PC) and meet them with LOD chains, decimation, merged materials, atlases and trim sheets.

- Source: https://github.com/el4cteo/blender-skills/blob/6a3a46fe136f07a00f27ac961d6cb3762057e7a0/skills/blender-game-optimization/SKILL.md
- Licence: MIT
- First published 2026-10-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/EL4CTEO/blender-skills)
- Also called: draw calls, game optimization, lod chain, poly budget
- 'draw calls' also names, in rank order: `method:batch-repeated-threejs-meshes-into-instancedmesh-by-measured-draw-calls`, `method:hold-a-three-js-mobile-frame-budget-by-the-measured-limit`, `method:optimize-threejs-games`

## When to use

An asset or scene is too heavy for its real-time target.

## Decide

Read the platform's budget first; reduce draw calls before triangles when materials dominate.

## Inputs

Asset, target platform.

## Method

Measure triangles, materials, textures and bones; compare to the platform table; build LODs; decimate by the right mode; merge materials and atlas textures; instance repeats; re-measure.

## Expected artifact

Optimised asset and LODs within budget.

## Check

Measured counts are under the platform budget and the QA gate still passes.

## Failure clue

Decimating deforming areas and breaking skinning.

## Provenance

el4cteo/blender-skills skills/blender-game-optimization/SKILL.md

## Links

- part of [blender-skills (EL4CTEO)](../repo/el4cteo--blender-skills.md) (`repo:el4cteo/blender-skills`): method:budget-assets-per-target-platform provenance names 'el4cteo blender skills'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- uses [blender](../tool/blender.md) (`tool:blender`): method:budget-assets-per-target-platform provenance names 'blender'
