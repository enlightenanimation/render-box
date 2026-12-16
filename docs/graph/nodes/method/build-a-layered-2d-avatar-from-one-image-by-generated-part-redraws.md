# Build a layered 2D avatar from one image by generated part redraws

Method · `method:build-a-layered-2d-avatar-from-one-image-by-generated-part-redraws`

Turn one character image into a rigged 2D avatar: an image model redraws each part separately (hairless body, extended neck, eyes, mouth key sheets), tools cut and place them, and engine changes are pixel-checked on reference models.

- Source: https://github.com/rotejin/keshin2d/blob/ff2cfd99816e11b31e4f81f14c95241a310e6765/README.en.md
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/rotejin/Keshin2D)
- Also called: image to 2d rig, keshin2d, live2d style avatar
- 'keshin2d' also names, in rank order: `repo:rotejin/keshin2d`

## When to use

A user wants a moving, expressive 2D avatar from a single drawing.

## Decide

All drawing goes through the image model; code only cuts, places and keys. Draw connected things together, then split; give each moving part an underlay.

## Inputs

One character image the user owns, a part list, the reference model to copy prompt numbers from.

## Method

1) Check tools. 2) Make a front base image. 3) Generate part redraws by numbered prompts (hairless, neck-down, cleaned eyes, brows, ears, head). 4) Draw eye and mouth key sheets and key them. 5) Place parts by measured colours and positions. 6) Add physics for soft and rigid ornaments. 7) Shoot nine-direction stills and compare.

## Expected artifact

A model folder (model.json plus part PNGs) that runs in the WebGL2 viewer.

## Check

Large captures (800 px or more) of every pose, eyes and mouth at high zoom, and pixel comparison of the bundled models before and after any engine change.

## Failure clue

Doubled neck after a reference image showed another layer; mouth moves position between expressions; colours named from memory instead of measured.

## Provenance

rotejin/keshin2d partsgen/MASTER_PROMPT.md, AGENTS.md

## Links

- part of [Keshin2D](../repo/rotejin--keshin2d.md) (`repo:rotejin/keshin2d`): method:build-a-layered-2d-avatar-from-one-image-by-generated-part-redraws provenance names 'rotejin keshin2d'

## Linked from

- [Avatar engine pose-grid pixel regression](../verifier/avatar-engine-pose-grid-pixel-regression.md) (`verifier:avatar-engine-pose-grid-pixel-regression`) verifies this
