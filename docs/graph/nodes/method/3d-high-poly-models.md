# High-poly model detail by scale, with runtime LODs

Method · `method:3d-high-poly-models`

Build close-up detail where the camera sees it, split into silhouette, surface form and microdetail, keep a high master, and export validated glTF with LODs and proportional shadow cost.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-high-poly-models/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: LOD, faceted geometry fix, high poly
- 'lod' also names, in rank order: `skill:render-box-3d-game-ready-model-and-prop`

## When to use

A request for high polygon counts, ultra-real models or removal of visible faceting.

## Decide

Use geometry for silhouette and visible form, normal/texture for microdetail; spend curve segments where projected curvature is visible.

## Inputs

Reference, hero angle, closest approach, current triangle and draw-call counts, target hardware.

## Method

Measure current triangles and draw calls; keep an authored master; add silhouette geometry, bevels and seams at visible scales; bake microdetail to maps; export GLB checking units, transforms, UVs and normals; build LODs and limit shadow geometry.

## Expected artifact

A detailed master and a validated runtime GLB with LODs.

## Check

Compare silhouettes at hero range and grazing angles; record triangle and draw-call counts before and after.

## Failure clue

Faceted rims at close range, huge counts spent on tiny distant parts, shadow passes dominating frame time.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-high-poly-models/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-high-poly-models provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/3d-high-poly-models/SKILL.md names 'three'
