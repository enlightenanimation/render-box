# Convert focal-normalised inverse depth to metres

Method · `method:convert-focal-normalized-inverse-depth-to-metres`

Depth Pro style networks predict inverse depth normalised by focal length; metric depth is f_px / (width x inverse_depth), with f_px from EXIF or the network's field-of-view head.

- Source: https://github.com/apple-aiml-research/ml-depth-pro-2/blob/aa389cbb0b74341664ed663a0966c859905cd6c0/AGENTS.md
- First published 2026-11-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/apple-aiml-research/ml-depth-pro-2)
- Also called: Depth Pro 2, inverse depth, metric depth
- 'depth pro 2' also names, in rank order: `repo:apple-aiml-research/ml-depth-pro-2`
- 'metric depth' also names, in rank order: `repo:apple-aiml-research/ml-depth-pro-2`, `method:anchor-relative-depth-to-metric-with-sparse-measurements`

## When to use

Using a monocular metric depth model's raw output in a 3D or compositing pipeline.

## Decide

Prefer the photo's EXIF focal length when present; otherwise the estimated one.

## Inputs

Image, raw network output, focal length in pixels, image width.

## Method

Load the image upright with its EXIF focal; run the model; convert with depth = f_px / (width x inv); for video use the streaming session; keep weights in a local checkpoints folder to avoid downloads.

## Expected artifact

Depth map in metres.

## Check

Print the focal length used and the depth range; check a known distance in the scene.

## Failure clue

Depth off by a scale factor when the wrong focal or width is used.

## Provenance

github.com/apple-aiml-research/ml-depth-pro-2 AGENTS.md

## Links

- part of [Depth Pro 2](../repo/apple-aiml-research--ml-depth-pro-2.md) (`repo:apple-aiml-research/ml-depth-pro-2`): method:convert-focal-normalized-inverse-depth-to-metres summary names 'metric depth'
