# Choose texture resolution from projected pixel coverage

Method · `method:3d-high-resolution-textures`

Pick PBR map resolution from the closest view's projected coverage, match texel density, orient UVs to the material, and deliver with mipmaps, anisotropy and progressive loading.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-high-resolution-textures/SKILL.md
- Also called: PBR maps, mipmaps, texel density, texture resolution

## When to use

Close-up materials look soft, or textures cost too much download or GPU memory.

## Decide

Size each map by visible UV coverage at the nearest camera (about 2x the pixels a tile spans), lower for smooth maps like roughness.

## Inputs

Hero surfaces, nearest camera distance, render scale, source textures.

## Method

Estimate projected pixels per tile; choose resolution per map; match texel density across joined surfaces; orient grain or weave to the member; enable mipmaps and anisotropic filtering; ship compressed, cacheable assets progressively.

## Expected artifact

A PBR texture set sized to the view.

## Check

Inspect at close and grazing angles at display resolution, then far away; check seams, grain direction and mip shimmer.

## Failure clue

8K maps everywhere, mismatched density at joins, upscaled sources with no real detail.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-high-resolution-textures/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`)
- requires [three](../tool/three.md) (`tool:three`)
