# Feed the video model a flat grey greybox, not the colourful review render

Method · `method:feed-the-video-model-a-flat-grey-greybox-not-the-review-render`

Render two passes from one greybox: an outlined, coloured, labelled review pass for people and a flat-lit grey model pass for the generator, because anything visible in the reference can leak into the result.

- Source: https://github.com/7ohnson/VLM-Generation-Harness/blob/2c64ed4ddcbc6f002e3afd15c7c7492ddd0ae0ca/docs/02-ironclad-rules.md
- First published 2026-08-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/7ohnson/VLM-Generation-Harness)
- Also called: flat light previs, review pass vs model pass, two-channel greybox

## When to use

A greybox clip is about to be sent as the reference channel to a video model.

## Decide

Send geometry and motion only: no outlines, burned-in shot labels, saturated role colours or cast shadows; untextured props; directionless flat light.

## Inputs

Greybox scene in Blender.

## Method

1) Render a review pass with outlines, role colours and labels for human sign-off. 2) Render the model pass with identical geometry, flat light, grey only. 3) Audit that the geometry matches between passes. 4) Build openings that cameras look through as real gaps, never glass panels. 5) Give human proxies limbs and a facing direction.

## Expected artifact

A grey reference clip whose only information is moving geometry and camera.

## Check

Frame-compare the two passes for identical silhouettes; check no text or colour is present in the model pass.

## Failure clue

Placeholder blocks become props, flat light copies through, role colours become clothing, labels appear on screen.

## Provenance

7ohnson/VLM-Generation-Harness docs/02-ironclad-rules.md at 2c64ed4d

## Links

- part of [VLM-Generation-Harness](../repo/7ohnson--vlm-generation-harness.md) (`repo:7ohnson/vlm-generation-harness`): method:feed-the-video-model-a-flat-grey-greybox-not-the-review-render provenance names '7ohnson vlm generation harness'
- uses [blender](../tool/blender.md) (`tool:blender`): method:feed-the-video-model-a-flat-grey-greybox-not-the-review-render inputs names 'blender'
