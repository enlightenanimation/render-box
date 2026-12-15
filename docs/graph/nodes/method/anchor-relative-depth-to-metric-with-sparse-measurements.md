# Anchor relative depth to metric with sparse measurements

Method · `method:anchor-relative-depth-to-metric-with-sparse-measurements`

Use sparse sensor anchors to estimate scale and offset in relative disparity with a robust fit. Validate on separate measurements before using metric depth.

- Source: https://arxiv.org/html/2412.14103v1
- First published 2024-12-18 (day; first version of the paper) · [source](https://arxiv.org/abs/2412.14103v1)
- Also called: metric depth, scale shift depth
- 'metric depth' also names, in rank order: `repo:apple-aiml-research/ml-depth-pro-2`, `method:convert-focal-normalized-inverse-depth-to-metres`

## When to use

video.depth gives relative depth but a shot needs real distances (set matching, fog by metres, camera solve).

## Decide

Use known measurements as anchors rather than trusting a metric depth model blind.

## Inputs

Relative depth map; three or more pixels with known metric depth (LiDAR points, known object sizes, a solved camera).

## Method

Convert relative depth to the model's disparity or depth space; least-squares fit scale and shift on the anchors (robustly, dropping outliers); apply; optionally fit a low-order correction field when anchors are many.

## Expected artifact

Metric depth map with residuals reported at the anchors.

## Check

Hold out one anchor; its predicted distance stays within the tolerance of the shot.

## Failure clue

Good fit near anchors but bent planes far from them, a sign the scale-shift model is too simple.

## Provenance

saved reference

## Links

- cites [Depth Anything with Any Prior](../paper/sparse-plus-relative-depth-fusion.md) (`paper:sparse-plus-relative-depth-fusion`): paper:sparse-plus-relative-depth-fusion summary names 'metric depth'
- uses [video.depth](../op/video.depth.md) (`op:video.depth`): method:anchor-relative-depth-to-metric-with-sparse-measurements trigger names 'video depth'
