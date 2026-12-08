# Budget assets per target platform

Method · `method:budget-assets-per-target-platform`

Set triangle, material, texture and bone budgets per platform (mobile, Roblox, web, VR, console, PC) and meet them with LOD chains, decimation, merged materials, atlases and trim sheets.

- Source: https://github.com/el4cteo/blender-skills/tree/main/skills/blender-game-optimization
- Licence: MIT
- Also called: draw calls, game optimization, lod chain, poly budget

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

- part of [blender-skills (EL4CTEO)](../repo/el4cteo--blender-skills.md) (`repo:el4cteo/blender-skills`)
- requires [blender](../tool/blender.md) (`tool:blender`)
