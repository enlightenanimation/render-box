# Make seamless tiles by text edge check and 3x3 stamp

Method · `method:make-seamless-tiles-by-text-edge-check-and-3x3-stamp`

Fix the grid from the game, draw a tile's interior, make first/last columns and rows continue in the text grid, then stamp 3x3 to spot seams; keep repeating tiles low-contrast and put features in variants.

- Source: https://github.com/with-pebbly/aseprite-ai-artist/blob/cd1bd2fa812b7bd2bdfb02c90462d986a33745f8/skills/tileset/SKILL.md
- First published 2026-09-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/with-pebbly/aseprite-ai-artist)
- Also called: autotile blob-47, seamless tile, tileset
- 'tileset' also names, in rank order: `skill:render-box-2d-sprite-tileset-and-ui-kit`

## When to use

Level art, terrain or anything that repeats.

## Decide

Decide tile size first; check edges exactly in text, judge repetition visually when tiled.

## Inputs

Tile size, palette.

## Method

Interior first; one edge; read first and last columns as text and make them continue; same for rows; stamp a 3x3 block and preview; build autotile sets or deduplicate a mockup into tiles; export for Tiled or Godot.

## Expected artifact

Seamless tiles and tileset export.

## Check

3x3 stamp shows no seam lines or visible repeat grid.

## Failure clue

Distinctive feature repeated into a visible grid; off-by-one edge pixels.

## Provenance

github.com/with-pebbly/aseprite-ai-artist skills/tileset

## Links

- part of [Aseprite AI Artist](../repo/with-pebbly--aseprite-ai-artist.md) (`repo:with-pebbly/aseprite-ai-artist`): method:make-seamless-tiles-by-text-edge-check-and-3x3-stamp provenance names 'with pebbly aseprite ai artist'
- uses [Aseprite](../tool/aseprite.md) (`tool:aseprite`): method:make-seamless-tiles-by-text-edge-check-and-3x3-stamp provenance names 'aseprite'
