# Verify both GPU and CPU paths of a palette recolor

Method · `method:verify-both-gpu-and-cpu-paths-of-a-palette-recolor`

When sprite recolouring has a WebGL path and a CPU fallback, check output from both because only one runs on a given machine and they can disagree.

- Source: https://github.com/liberatedpixelcup/universal-lpc-spritesheet-character-generator/blob/5062450da9533a28e24c80fb5da959af3c225b82/.agents/skills/canvas-render/SKILL.md
- First published 2013-02-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator)
- Also called: WebGL vs CPU recolor, palette swap parity

## When to use

Editing palette recolour, z-order or masks in a layered sprite renderer.

## Decide

Force the fallback path explicitly and compare.

## Inputs

Sprite layers, palettes.

## Method

Render with GPU path; force CPU mode and render again; diff images.

## Expected artifact

Matching recoloured sheets.

## Check

Pixel diff between the two paths is zero.

## Failure clue

Colours off by rounding on one path.

## Provenance

liberatedpixelcup/universal-lpc-spritesheet-character-generator .agents/skills/canvas-render/SKILL.md

## Links

- part of [Universal LPC Spritesheet Character Generator](../repo/liberatedpixelcup--universal-lpc-spritesheet-character-generator.md) (`repo:liberatedpixelcup/universal-lpc-spritesheet-character-generator`): method:verify-both-gpu-and-cpu-paths-of-a-palette-recolor provenance names 'liberatedpixelcup universal lpc spritesheet character generator'
