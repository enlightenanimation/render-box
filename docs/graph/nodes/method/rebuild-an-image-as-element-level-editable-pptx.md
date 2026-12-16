# Rebuild an image as element-level editable PPTX

Method · `method:rebuild-an-image-as-element-level-editable-pptx`

Reconstruct a figure or screenshot as native PowerPoint text, shapes, connectors and separate pictures, never a flattened image behind invisible text.

- Source: https://github.com/arinin77/image2editable-ppt/blob/e4165af6bb479ac1b8bb5573162108c453a751cc/skills/image-to-editable-pptx/SKILL.md
- First published 2026-10-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/Arinin77/image2editable-ppt)
- Also called: figure to pptx, image to editable ppt, 图片可编辑化

## When to use

A user wants a diagram, paper figure or generated layout editable in PowerPoint.

## Decide

Map each source element to its native representation (text, shape, connector, chart, picture) and say honestly which parts are only replaceable pictures.

## Inputs

The source image (or vector original), fonts, any icon assets.

## Method

Read the image at full resolution; verify text with OCR as a start only; write an element map (name, type, content, bounds, layer, connections); build the canvas, native shapes, independent assets, text and connectors with semantic names; render the PPTX back and compare with the source.

## Expected artifact

A PPTX with named native objects and a render for comparison.

## Check

Render-back side by side with the source; text equals verified source text; connectors join the right elements.

## Failure clue

Whole-slide image with hidden text, or a diagram sliced into picture tiles.

## Provenance

skills/image-to-editable-pptx/SKILL.md, arinin77/image2editable-ppt@e4165af6

## Links

- implements [PowerPoint deck](../format/pptx.md) (`format:pptx`): method:rebuild-an-image-as-element-level-editable-pptx summary names 'powerpoint'
- part of [Image2EditablePPT](../repo/arinin77--image2editable-ppt.md) (`repo:arinin77/image2editable-ppt`): method:rebuild-an-image-as-element-level-editable-pptx provenance names 'arinin77 image2editable ppt'
