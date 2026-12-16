# Draw game art as text specs that scripts render and check

Method · `method:draw-game-art-as-text-specs-rendered-and-checked-by-scripts`

The model writes pixel specs, portable SVG, rigs, FX, autotile and layout specs as text; scripts render them palette-exactly and run QA and review sheets.

- Source: https://github.com/0x0funky/agent-sprite-forge/blob/7c9266a681eb78b0061fe3a497274b4576acf71a/skills/codeart2d/SKILL.md
- First published 2026-04-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/0x0funky/agent-sprite-forge)
- Also called: code drawn sprites, codeart2d, pixelspec
- 'pixelspec' also names, in rank order: `method:design-with-an-image-model-then-interpret-into-pixels`

## When to use

No image route exists, or the user asks for code-drawn art.

## Decide

Use for flat sprites, icons, UI, seam-proven autotiles and layouts; not for painterly or likeness art.

## Inputs

Palette JSON, spec files (PixelSpec, SVG, rig, anim, layout, parallax).

## Method

1) Write the spec. 2) Render with the kit. 3) Run palette, seam and collision checks. 4) Produce a review sheet. 5) Label the result as code-drawn.

## Expected artifact

Rendered PNG/SVG assets with QA report.

## Check

Every pixel in palette; autotile seams match; layout reachable.

## Failure clue

Off-palette colours from antialiasing; tiles that seam on one edge pair only.

## Provenance

https://github.com/0x0funky/agent-sprite-forge/blob/7c9266a681eb78b0061fe3a497274b4576acf71a/skills/codeart2d/SKILL.md

## Links

- alternative to [Write a sprite master-still prompt in fixed clause order](write-a-sprite-master-still-prompt-in-fixed-clause-order.md) (`method:write-a-sprite-master-still-prompt-in-fixed-clause-order`): code-drawn route used when no image model route exists
- part of [Agent Sprite Forge](../repo/0x0funky--agent-sprite-forge.md) (`repo:0x0funky/agent-sprite-forge`): method:draw-game-art-as-text-specs-rendered-and-checked-by-scripts provenance names '0x0funky agent sprite forge'

## Linked from

- [Author pixel sprites as text grids compiled to an atlas](author-pixel-sprites-as-text-grids-compiled-to-an-atlas.md) (`method:author-pixel-sprites-as-text-grids-compiled-to-an-atlas`) alternative to this
