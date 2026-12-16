# Estimate world up from a consensus of per-frame gravity readings

Method · `method:estimate-world-up-from-a-consensus-of-per-frame-gravity-readings`

Align a video reconstruction to gravity by rotating each frame's camera-space up estimate into world space, keeping only low-uncertainty background-rich frames, finding the largest agreeing cluster within a few degrees, and refusing when too few agree or the spread is wide.

- Source: https://github.com/toyxyz/toyxyz_rgbmocap/blob/90f5a4fee34d6a8a6099113f22020f4a92ddeaaf/mocap/prompthmr_gravity.py
- First published 2026-10-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/toyxyz/toyxyz_RGBMocap)
- Also called: geocalib consensus, gravity alignment mocap, world up vector

## When to use

A monocular mocap or reconstruction needs a world vertical, especially with a moving camera.

## Decide

Require at least max(3, half plus one) reliable samples; inlier radius about 6 degrees; reject if the 90th percentile spread exceeds 5 degrees.

## Inputs

Per-frame up estimates with uncertainty and background fraction, per-frame camera rotations.

## Method

Filter samples by uncertainty (0 to 10 degrees) and background share (at least 25%); rotate into world; pick the sample with most neighbours within 6 degrees; average its inliers on the sphere; check spread; else raise a named error.

## Expected artifact

One world up vector with its inlier set and spread.

## Check

Spread under threshold; enough inliers after compensating for camera motion.

## Failure clue

Samples disagree after motion compensation; few background pixels in close-up shots.

## Provenance

toyxyz/toyxyz_rgbmocap mocap/prompthmr_gravity.py

## Links

- part of [RGB MoCap](../repo/toyxyz--toyxyz_rgbmocap.md) (`repo:toyxyz/toyxyz_rgbmocap`): method:estimate-world-up-from-a-consensus-of-per-frame-gravity-readings provenance names 'toyxyz toyxyz rgbmocap'
- uses [PromptHMR](../repo/yufu-wang--prompthmr.md) (`repo:yufu-wang/prompthmr`): method:estimate-world-up-from-a-consensus-of-per-frame-gravity-readings provenance names 'prompthmr'
