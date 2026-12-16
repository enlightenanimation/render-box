# State an exact numeric colormap for dense video targets

Method · `method:state-an-exact-numeric-colormap-for-dense-video-targets`

When a video target encodes a measured field (depth, displacement, attention), give the exact colour nodes and units in the prompt so every pixel decodes back to a number.

- Source: https://github.com/hokindeng/omni-reason/blob/1bd15db51f69e215bd903d4873ffe41cc9b9bf03/pipelines/tasks/tv2v/Task_574/prompt.txt
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/hokindeng/omni-reason)
- Also called: TURBO LUT, dense prediction video, depth colormap, heatmap target

## When to use

The answer is a per-pixel quantity rendered as colour (depth, motion magnitude, gaze heat, telemetry plots).

## Decide

Freeze one linear colour map with named value-to-RGB nodes, the unit, the valid range and the colour for invalid values; never leave the palette to the model.

## Inputs

Measured field per frame, its unit and range, a fixed LUT with node values.

## Method

List the value nodes and their RGB (or LUT index), interpolate linearly between them, state how invalid or out-of-range values render, and state frame correspondence (for example target t describes input t to t+1).

## Expected artifact

A target video whose colours invert to the measured values within quantization error.

## Check

Invert the colour map on decoded frames and compare with the source measurement; check invalid regions carry the declared colour.

## Failure clue

Unstated range or unit, perceptual maps without nodes, off-by-one frame alignment.

## Provenance

hokindeng/omni-reason prompts Task_415 (depth TURBO LUT), Task_574 (3D displacement), Task_504 (attention heatmap)

## Links

- part of [Omni-Reason](../repo/hokindeng--omni-reason.md) (`repo:hokindeng/omni-reason`): method:state-an-exact-numeric-colormap-for-dense-video-targets provenance names 'hokindeng omni reason'
