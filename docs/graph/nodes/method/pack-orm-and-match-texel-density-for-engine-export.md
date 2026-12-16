# Pack ORM maps and match texel density for engine export

Method · `method:pack-orm-and-match-texel-density-for-engine-export`

Compute texel density as pixels per metre, scale every visible UV island to one reference density (allow lower density only for non-adjacent background modules), and pack AO, roughness and metallic into R, G, B of one linear texture named T_Asset_ORM.

- Source: https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/uv-workflow/references/texel-density.md
- First published 2026-07-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/arjun988/blender-skills)
- Also called: channel packing, orm packing, texel density, trim sheet
- 'texel density' also names, in rank order: `method:3d-high-resolution-textures`

## When to use

Textures for a game engine need consistent sharpness and fewer samplers.

## Decide

Use Unreal's R=AO G=roughness B=metallic order unless the target shader states another.

## Inputs

Unwrapped mesh, baked AO, roughness and metallic maps.

## Method

Density = texture resolution / physical size (2048 px over 2 m = 1024 px/m). Pick a reference island, scale all islands to it; give each UDIM tile its own documented density. Combine the three greyscale maps in the compositor into one RGB image and save it linear (not sRGB).

## Expected artifact

T_Asset_BC, T_Asset_N and T_Asset_ORM textures at even density.

## Check

Checker texture shows even squares across the model; engine material reads the right channel for each input.

## Failure clue

Washed-out roughness means the ORM was saved with an sRGB transfer.

## Provenance

https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/texture-workflow/references/orm-packing.md; https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/uv-workflow/references/texel-density.md

## Links

- part of [blender-skills (arjun988)](../repo/arjun988--blender-skills.md) (`repo:arjun988/blender-skills`): method:pack-orm-and-match-texel-density-for-engine-export provenance names 'arjun988 blender skills'
- uses [blender](../tool/blender.md) (`tool:blender`): method:pack-orm-and-match-texel-density-for-engine-export provenance names 'blender'
