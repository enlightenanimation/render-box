# Convert an image to a bead pattern with palette matching and despeckle

Method · `method:convert-an-image-to-a-bead-pattern-with-palette-matching-and-despeckle`

Map an image to a fixed-size grid, match each cell to the nearest colour in a real bead palette, remove isolated beads and optionally merge rare colours, then print counts and construction sheets.

- Source: https://github.com/zwhy149/bead-grid-studio/blob/62b4d9b3f36874e9e9c89364ecc6cc02679ab88d/CHANGELOG.md
- First published 2026-08-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/zwhy149/bead-grid-studio)
- Also called: cross stitch, fuse bead pattern, palette quantize, perler beads, pixel pattern

## When to use

A picture must become a buildable pixel pattern in a fixed physical palette.

## Decide

Quantise to the real palette codes, then despeckle; quote counts only from the tool output.

## Inputs

Image, grid size, palette (for example 221 codes).

## Method

Fit and resample to the grid, match colours in a perceptual space, despeckle isolated cells, optionally merge rare colours, count beads per code, export a printable sheet.

## Expected artifact

Pattern grid with colour codes and counts.

## Check

Golden fixtures (gradients, extreme aspect, transparency) produce stable patterns.

## Failure clue

Banding on gradients; fragile isolated beads.

## Provenance

zwhy149/bead-grid-studio docs/algorithm.md, anna-app/executas/bead-craft-coach/SKILL.md

## Links

- part of [bead-grid-studio](../repo/zwhy149--bead-grid-studio.md) (`repo:zwhy149/bead-grid-studio`): method:convert-an-image-to-a-bead-pattern-with-palette-matching-and-despeckle provenance names 'zwhy149 bead grid studio'
- uses [PNG](../format/png.md) (`format:png`): read in zwhy149/bead-grid-studio at 62b4d9b3f368: ARCHITECTURE.md names 'png'
