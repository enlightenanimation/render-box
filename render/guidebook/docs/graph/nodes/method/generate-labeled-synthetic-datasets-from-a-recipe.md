# Generate labelled synthetic datasets from a recipe

Method · `method:generate-labeled-synthetic-datasets-from-a-recipe`

Describe a vision dataset as a versioned recipe (classes, scene type, randomization, sensors, formats) and render it with labels taken from geometry ID passes, never from image models.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/archive/200-twin-01-synthetic-data-studio.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: domain randomization dataset, synthetic data
- 'synthetic data' also names, in rank order: `skill:render-box-synthetic-dataset-with-labels`, `method:render-annotated-synthetic-training-images-with-blenderproc`

## When to use

Training data for detection or segmentation from 3D assets.

## Decide

Labels come from projected geometry; any photoreal pass must not move them.

## Inputs

Asset list, scene recipe, randomization ranges, sensor list, counts.

## Method

Validate the recipe with one shared module; preview frames with instance-ID, semantic, depth and box overlays; batch render with Kubric and Infinigen scenes; write COCO, YOLO and KITTI plus a manifest and a report with seed, recipe hash and class histogram; key jobs by recipe hash.

## Expected artifact

Zipped dataset with labels and report.json.

## Check

Overlay boxes and masks on sampled frames; class histogram matches requested counts.

## Failure clue

Labels drift from pixels after an image-model enhancement pass.

## Provenance

repo:nirholas/three.ws prompts/archive/200-twin-01-synthetic-data-studio.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:generate-labeled-synthetic-datasets-from-a-recipe provenance names 'nirholas three ws'
- requires [Infinigen](../repo/princeton-vl--infinigen.md) (`repo:princeton-vl/infinigen`): method:generate-labeled-synthetic-datasets-from-a-recipe method names 'infinigen'
