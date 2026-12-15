# Carry far-depth uncertainty from a disparity quantizer

Method · `method:carry-far-depth-uncertainty-from-a-disparity-quantizer`

A fixed disparity step represents wider metric uncertainty as depth grows.

- Source: docs/methods-compositing-vfx.md#carry-far-depth-uncertainty-from-a-disparity-quantizer
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-compositing-vfx.md#carry-far-depth-uncertainty-from-a-disparity-quantizer)

## Decide

Compute near and far bounds from focal length, baseline and neighboring disparity values. Treat invalid or nonpositive denominator as unavailable under the chosen camera model.

## Expected artifact

Both recover their nominal depths and the far interval is wider. The error reaches an unbounded far side when the denominator can reach zero.

## Check

With focal-baseline product 80, compare disparities 20 and 4 with the same positive half-pixel error.

## Failure clue

With focal-baseline product 80, compare disparities 20 and 4 with the same positive half-pixel error. The error reaches an unbounded far side when the denominator can reach zero.

## Provenance

[Pinned upstream reference](https://github.com/ros2/common_interfaces/blob/7d534f0f041c9ff108033e05790b27c48c68126a/stereo_msgs/msg/DisparityImage.msg#L10) · [Upstream terms](https://github.com/ros2/common_interfaces/blob/7d534f0f041c9ff108033e05790b27c48c68126a/stereo_msgs/package.xml) (Apache-2.0 (stereo_msgs package declaration)).
