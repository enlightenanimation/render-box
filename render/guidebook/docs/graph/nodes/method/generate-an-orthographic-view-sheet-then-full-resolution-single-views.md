# Generate an orthographic view sheet first, then each view alone at full resolution

Method · `method:generate-an-orthographic-view-sheet-then-full-resolution-single-views`

Prompt a 2x2 orthographic sheet for consistency, then each main view alone at full resolution from sheet plus photo; for scenes rectify visible planes by homography and generate only hidden parts.

- Source: https://github.com/chingswy/unrender/blob/9b9a61d69f242a5b1cee5bbc949e0aaed88e5065/references/methods/view_prompts.md
- First published 2026-12-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/chingswy/unrender)
- Also called: character turnaround, homography rectify, multi view generation for modelling, orthographic views
- 'character turnaround' also names, in rank order: `skill:render-box-character-showcase-and-turnaround`
- 'orthographic views' also names, in rank order: `skill:render-box-character-showcase-and-turnaround`

## When to use

Modelling an object, character or scene in code from one or a few reference images.

## Decide

Consistency from one sheet, resolution from single views; never generate what the photo already shows of a scene.

## Inputs

Reference images, an image generation model, OpenCV.

## Method

1) Describe the subject (parts, colours, materials, text, positions) and what must stay identical. 2) Ask for layout, never pixel size; keep native output. 3) 2x2 sheet, crop. 4) Single full-res views from sheet plus photo. 5) Close-ups from crops. 6) Align views by landmarks later. 7) For scenes rectify planes with a homography.

## Expected artifact

Consistent front/side/back/top references for modelling.

## Check

Landmarks (base line, top, joints) align across views; counts and colours match the reference.

## Failure clue

Small sheet cells used directly as modelling references; resizing outputs breaking alignment.

## Provenance

chingswy/unrender references/methods/view_prompts.md, SKILL.md

## Links

- part of [unrender](../repo/chingswy--unrender.md) (`repo:chingswy/unrender`): method:generate-an-orthographic-view-sheet-then-full-resolution-single-views provenance names 'chingswy unrender'
- uses [Rebuild a photo as readable Blender code](rebuild-a-photo-as-readable-blender-code.md) (`method:rebuild-a-photo-as-readable-blender-code`): method:generate-an-orthographic-view-sheet-then-full-resolution-single-views provenance names 'unrender'
