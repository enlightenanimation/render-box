# Approximate PS1-era rendering in Blender

Method · `method:approximate-ps1-era-rendering-in-blender`

Get a PS1/PSX look by budget and render settings: 50-500 triangles per prop, 64-256 px nearest-filtered textures, flat or per-vertex lighting from one directional plus ambient, mandatory distance fog, optional vertex snapping, render at 320x240 or 640x480 with anti-aliasing off and upscale.

- Source: https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/lowpoly-style/references/ps1-aesthetic.md
- First published 2026-07-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/arjun988/blender-skills)
- Also called: affine texture, ps1 look, psx horror, retro low poly

## When to use

A shot or asset must read as 1990s console 3D.

## Decide

Fake the era with budgets, filtering and resolution, not with post blur; leave affine warp to the engine and note it in export.

## Inputs

Scene, target look (PS1 or PSX horror).

## Method

Remove bevels, merge coplanar faces, keep triangles. Set textures to closest filtering at 128-256 px (64-128 for horror props). Flat-shade meshes; one directional light plus ambient; add distance fog to hide draw distance. Optionally snap vertices to a 0.01 m grid. Render small with anti-aliasing off and scale up.

## Expected artifact

Low-resolution renders with crunchy pixels, fogged depth and the era's budgets.

## Check

Compare frame with an era reference; triangle and texture sizes inside the table.

## Failure clue

Smooth shading or filtered mips make it read as modern low poly.

## Provenance

https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/lowpoly-style/references/ps1-aesthetic.md; https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/psx-horror-style/references/psx-horror-budgets.md

## Links

- part of [blender-skills (arjun988)](../repo/arjun988--blender-skills.md) (`repo:arjun988/blender-skills`): method:approximate-ps1-era-rendering-in-blender provenance names 'arjun988 blender skills'
- uses [blender.render](../op/blender.render.md) (`op:blender.render`): read in arjun988/blender-skills at 904f095d8f36: .claude/skills/lowpoly-style/references/ps1-aesthetic.md names 'blender', which op:blender.render runs (tool:blender)
- uses [blender](../tool/blender.md) (`tool:blender`): method:approximate-ps1-era-rendering-in-blender provenance names 'blender'
