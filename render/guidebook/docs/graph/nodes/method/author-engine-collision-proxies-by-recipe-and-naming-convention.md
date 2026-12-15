# Author engine collision proxies by recipe and naming convention

Method · `method:author-engine-collision-proxies-by-recipe-and-naming-convention`

Build simple collision from primitives per asset type (crate one box, chair seat box plus leg boxes, character capsule, vehicle 3-8 convex pieces) and name it for the target engine: UCX_SM_Name_## convex pieces sharing the render pivot for Unreal, COL_ meshes or shapes for Unity and Godot.

- Source: https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/collision-proxy/SKILL.md
- First published 2026-07-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/arjun988/blender-skills)
- Also called: collision proxy, convex collider naming, ucx collision

## When to use

A game asset needs physics collision before export.

## Decide

Choose the fewest convex primitives that keep gameplay contact right; inset slightly where players snag.

## Inputs

Render mesh, target engine.

## Method

Pick the recipe for the asset class, model the pieces convex in COL_Collision, keep the render mesh's pivot, apply transforms, name per engine, export together and confirm the engine associates them.

## Expected artifact

Convex proxy meshes named for the engine's importer.

## Check

Engine import shows the collider attached and the player does not snag or fall through.

## Failure clue

Concave pieces or a different pivot make the importer ignore or misplace the collider.

## Provenance

https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/collision-proxy/references/collider-recipes.md; https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/collision-proxy/references/engine-naming.md

## Links

- part of [blender-skills (arjun988)](../repo/arjun988--blender-skills.md) (`repo:arjun988/blender-skills`): method:author-engine-collision-proxies-by-recipe-and-naming-convention provenance names 'arjun988 blender skills'
- uses [blender](../tool/blender.md) (`tool:blender`): method:author-engine-collision-proxies-by-recipe-and-naming-convention provenance names 'blender'
- uses [godot](../tool/godot.md) (`tool:godot`): method:author-engine-collision-proxies-by-recipe-and-naming-convention summary names 'godot'
- uses [Unity](../tool/unity.md) (`tool:unity`): method:author-engine-collision-proxies-by-recipe-and-naming-convention summary names 'unity'
- uses [Unreal Engine](../tool/unreal-engine.md) (`tool:unreal-engine`): method:author-engine-collision-proxies-by-recipe-and-naming-convention summary names 'unreal'
