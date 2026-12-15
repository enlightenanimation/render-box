# Prompt one avatar part redraw with keep, remove and extend lists

Method · `method:prompt-one-avatar-part-redraw-with-keep-remove-extend-lists`

Each image-model request for an avatar part names the attached reference, the output file, what to keep, what to erase to transparency and what hidden area to draw in, on the same canvas and style.

- Source: https://github.com/rotejin/keshin2d/blob/ff2cfd99816e11b31e4f81f14c95241a310e6765/partsgen/chars/kurage02/prompts/prompt_11.txt
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/rotejin/Keshin2D)
- Also called: layer inpaint prompt, occluded part completion, part redraw prompt

## When to use

A layered rig needs a part that is partly hidden in the source picture.

## Decide

Ask for one image per request with the image tool only; forbid code-based cutting or filling; keep position, size and colour fixed to the base.

## Inputs

The base or cropped part image, the target file name, the part's visible features.

## Method

Write: attached image and its role; output name; keep list (exact features, colours, shadow shapes); remove list (to transparent); extend list (what was hidden and how it continues); fixed canvas size; same style; transparent background; draw once and report the path.

## Expected artifact

One transparent PNG per part at the base canvas size.

## Check

Overlay the part on the base: kept pixels line up, filled area matches style, no extra objects.

## Failure clue

Model adds blur or gradient where flat cel shadow was asked; part shifts position; reference sheet contained another layer and it leaks in.

## Provenance

rotejin/keshin2d partsgen/tools/codex/prompt_*.txt and partsgen/chars/*/prompts

## Links

- part of [Keshin2D](../repo/rotejin--keshin2d.md) (`repo:rotejin/keshin2d`): method:prompt-one-avatar-part-redraw-with-keep-remove-extend-lists provenance names 'rotejin keshin2d'
