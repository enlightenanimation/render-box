# Anchor relative depth to metric with sparse measurements

Method · `method:anchor-relative-depth-to-metric-with-sparse-measurements`

Turn a network's relative depth into metric depth by fitting scale and shift (or a smooth correction) to a few known distances.

- Also called: metric depth, scale shift depth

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

post:1923421094385537521

## Links

- cites [Sparse-plus-relative depth fusion](../paper/sparse-plus-relative-depth-fusion.md) (`paper:sparse-plus-relative-depth-fusion`)
- uses [video.depth](../op/video.depth.md) (`op:video.depth`)
