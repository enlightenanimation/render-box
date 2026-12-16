# Prompt de-lit albedo and alpha cutout textures

Method · `method:prompt-delit-albedo-and-alpha-cutout-textures`

Prompt an image model for game textures as flat, orthographic, evenly lit albedo with no baked shadows, and for vegetation as alpha cutouts with the root line at the bottom edge and fixed margins; record requested versus returned size.

- Source: https://github.com/julian-adv/openmmo/blob/c3ef8b4c163437315e144c67138a77e9f07f42b8/doc/assets/dungeon-cave-prompts.json
- First published 2025-08-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/Julian-adv/OpenMMO)
- Also called: albedo prompt, foliage cutout, generated textures, seamless bark

## When to use

A real-time scene needs PBR base colours or foliage cards and no licensed texture library.

## Decide

Ask for de-lit surfaces so the engine's lighting is the only lighting; derive normals and mips in code.

## Inputs

Material list and how each is used (tileable ground, cards, crossed billboards).

## Method

Per asset: use case, asset type, subject detail, framing (seamless full-frame or single plant within 90 percent with transparent margins, base on bottom edge), uniform neutral diffuse light, no shadows, perspective, text or border; log the returned resolution; derive normal maps and coverage-preserving mipmaps at load.

## Expected artifact

Albedo and RGBA cutout textures with a prompt log.

## Check

Tile the ground texture 3x3 for seams; render cards under the scene's sun to check for baked shading.

## Failure clue

Baked directional shadows fighting scene light; black leaf interiors; returned size differs from requested.

## Provenance

github.com/samg-coder/bakedvoxellighting docs/*-prompts.md

## Links

- part of [OpenMMO](../repo/julian-adv--openmmo.md) (`repo:julian-adv/openmmo`): graph-locators.json: definition read in julian-adv/openmmo at c3ef8b4c163437315e144c67138a77e9f07f42b8, doc/assets/dungeon-cave-prompts.json
- part of [BakedVoxelLighting](../repo/samg-coder--bakedvoxellighting.md) (`repo:samg-coder/bakedvoxellighting`): method:prompt-delit-albedo-and-alpha-cutout-textures provenance names 'samg coder bakedvoxellighting'
- uses [PNG](../format/png.md) (`format:png`): read in julian-adv/openmmo at c3ef8b4c1634: doc/assets/dungeon-cave-prompts.json names 'png'
