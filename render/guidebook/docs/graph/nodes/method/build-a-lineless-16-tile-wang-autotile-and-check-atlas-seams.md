# Build a lineless 16-tile Wang autotile and check its atlas seams

Method · `method:build-a-lineless-16-tile-wang-autotile-and-check-atlas-seams`

Make terrain tilesets as 16-tile bitmask autotiles without external outlines, add weighted variants, and run a seam checker on the actual atlas that reports coordinates to inspect.

- Source: https://github.com/tolgrim-arch/pixelai-tools/blob/a7d04dde88a670976a82caa29f38b5df34bcbe4d/skills/pixelai-tilesets/SKILL.md
- First published 2026-11-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/Tolgrim-arch/PixelAI-Tools)
- Also called: autotile, bitmask tileset, tile seams, wang tiles
- 'autotile' also names, in rank order: `skill:render-box-2d-sprite-tileset-and-ui-kit`, `method:chain-autotiling-terrain-tilesets-pair-by-pair`
- 'tile seams' also names, in rank order: `method:anchor-each-upscale-tile-to-its-own-conditioning`
- 'wang tiles' also names, in rank order: `method:chain-autotiling-terrain-tilesets-pair-by-pair`

## When to use

A game needs ground, water or path tiles that join seamlessly in an engine tileset.

## Decide

Ground tiles stay lineless; outlines only for isolated props. Variants are weighted, not random noise.

## Inputs

Terrain materials; tile size; palette; engine target.

## Method

Generate the 16 bitmask cases per terrain pair with lineless style. Add variant tiles with weights. Export the atlas and engine resource. Run the seam check on the atlas and inspect the coordinates it reports; render a tilemap mockup that wraps.

## Expected artifact

A tileset atlas, variant weights and an engine resource file.

## Check

Seam check reports no edge mismatches; a wrapped mockup shows no visible grid.

## Failure clue

Outlines on ground tiles making a grid; variants that break the edge colours.

## Provenance

Tolgrim-arch/PixelAI-Tools skills/pixelai-tilesets/SKILL.md, samples/tiles-{variants,wrap} @a7d04dde

## Links

- part of [pixelai-tools](../repo/tolgrim-arch--pixelai-tools.md) (`repo:tolgrim-arch/pixelai-tools`): method:build-a-lineless-16-tile-wang-autotile-and-check-atlas-seams provenance names 'tolgrim arch pixelai tools'
- uses [PNG](../format/png.md) (`format:png`): read in tolgrim-arch/pixelai-tools at a7d04dde88a6: samples/tiles-variants/README.md names 'png'
