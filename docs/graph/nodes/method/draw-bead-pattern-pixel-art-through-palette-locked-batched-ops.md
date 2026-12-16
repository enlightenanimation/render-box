# Draw pixel art through a palette-locked tool surface instead of text-to-image

Method · `method:draw-bead-pattern-pixel-art-through-palette-locked-batched-ops`

Draw pixel art by sending structured operations to a small tool surface: match colours to a locked real palette by Oklab distance, draw in atomic batches, preview with a grid, export.

- Source: https://github.com/hhpetra/pixeldraw/blob/db567b54e1017128c6f88ee95012411fff84f6aa/CHANGELOG.md
- First published 2026-09-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/HHpetra/PixelDraw)
- Also called: bead pattern, palette matching, perler, pixel art mcp
- 'bead pattern' also names, in rank order: `repo:zwhy149/bead-grid-studio`

## When to use

Pixel art must use an exact physical palette (beads) and stay editable and checkable.

## Decide

Flat colour blocks, small colour count, no dithering; polygons and curves for large areas, grids and sprites for detail, symmetry and outline helpers.

## Inputs

Target colours, canvas size up to 128, palette pack.

## Method

Match colours (Oklab distance); list palette; create canvas locking the palette; draw batch; preview grid; fix; save.

## Expected artifact

A palette-exact pixel image.

## Check

Every pixel uses a palette entry; grid preview coordinates match intent.

## Failure clue

Many isolated single pixels mean noisy detail work.

## Provenance

https://github.com/hhpetra/pixeldraw/blob/db567b54e1017128c6f88ee95012411fff84f6aa/AGENTS.md

## Links

- alternative to [Design with an image model, then interpret into pixels](design-with-an-image-model-then-interpret-into-pixels.md) (`method:design-with-an-image-model-then-interpret-into-pixels`): image-first then pixel interpretation versus direct palette-locked drawing operations with no image model
- part of [PixelDraw](../repo/hhpetra--pixeldraw.md) (`repo:hhpetra/pixeldraw`): method:draw-bead-pattern-pixel-art-through-palette-locked-batched-ops provenance names 'hhpetra pixeldraw'
