# Embed the source spec inside the rendered PNG

Method · `method:embed-the-source-spec-inside-the-rendered-png`

Write the JSON specification that produced an image into the PNG's own text chunk so later agents can read, extend or re-render it without redrawing.

- Source: https://github.com/Tolgrim-arch/PixelAI-Tools/blob/a7d04dde88a670976a82caa29f38b5df34bcbe4d/README.md
- Status: proposed
- First published 2026-11-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/Tolgrim-arch/PixelAI-Tools)
- Also called: png metadata provenance, self-describing image, spec in png

## When to use

Deterministic renders (sprites, icons, diagrams) that agents will revise later.

## Decide

Store the spec with the pixels rather than in a side file that can drift.

## Inputs

JSON spec; deterministic renderer with fixed palette.

## Method

Render the spec; write it to a PNG iTXt or tEXt chunk with a version key; on edit, read the chunk, change the spec, re-render.

## Expected artifact

PNG whose embedded spec reproduces its pixels exactly.

## Check

Re-render from the embedded spec and compare bytes or pixels to the file.

## Failure clue

Re-render differs: the renderer is not deterministic or the spec was stripped by an optimiser.

## Provenance

github.com/Tolgrim-arch/pixelai-tools; saved reference

## Links

- implements [pixelai-tools](../repo/tolgrim-arch--pixelai-tools.md) (`repo:tolgrim-arch/pixelai-tools`): method:embed-the-source-spec-inside-the-rendered-png provenance names 'tolgrim arch pixelai tools'
