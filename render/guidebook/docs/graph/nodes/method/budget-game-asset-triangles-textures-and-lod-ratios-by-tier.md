# Budget game-asset triangles, textures and LOD ratios by tier

Method · `method:budget-game-asset-triangles-textures-and-lod-ratios-by-tier`

Pick a triangle and texture budget from the asset's tier (hero, standard, background, small) and class (prop, character, vehicle, weapon, modular kit), adjust by style, then build LODs at about 100/50/25/10 percent with a silhouette check at each transition.

- Source: https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/references/polycount-budgets.md
- First published 2026-07-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/arjun988/blender-skills)
- Also called: decimate lod, lod ratios, polycount budget, texture budget

## When to use

A game asset needs a polygon and texture target before modelling, or LODs before export.

## Decide

Budget from tier and platform first; protect silhouette over detail; switch distant foliage and rocks to impostors.

## Inputs

Asset class, tier, platform (mobile/console/PC), style.

## Method

Look up the range (for example hero prop 15k-50k triangles, modular 2 m wall 200-800, hero texture 2k-4k). Apply the style modifier (PS1/PS2 cuts 50-90 percent, horror 30-50). Generate LODs with planar decimate for hard surface and collapse for organic and foliage (LOD1 about half, LOD2 about a quarter); vehicles drop bolts and interiors first, trees go cards then crown clusters then a billboard. After each LOD rotate 360 degrees and compare the silhouette with LOD0; check normals, material slots, UVs and _LOD0..N naming.

## Expected artifact

LOD0..LOD3 meshes within budget, named SM_Asset_LODn.

## Check

Triangle counts read from the scene against the table; silhouette comparison at the transition distance.

## Failure clue

Identity lost at LOD1 means decimation was too aggressive or ran on the wrong method.

## Provenance

https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/references/polycount-budgets.md; https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/lod-pipeline/references/lod-budgets.md

## Links

- part of [blender-skills (arjun988)](../repo/arjun988--blender-skills.md) (`repo:arjun988/blender-skills`): method:budget-game-asset-triangles-textures-and-lod-ratios-by-tier provenance names 'arjun988 blender skills'
- uses [blender](../tool/blender.md) (`tool:blender`): method:budget-game-asset-triangles-textures-and-lod-ratios-by-tier provenance names 'blender'
