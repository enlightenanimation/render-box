# Synthesize stereo from depth with a validity-masked forward warp

Method · `method:synthesize-stereo-from-depth-with-validity-masked-forward-warp`

Make left and right eyes from one image and its depth by combining a smooth inverse warp with a depth-ordered forward warp, using the forward result only where its validity mask owns the pixel, then repair disocclusions.

- Source: https://github.com/visiondepth/visiondepth3d/blob/2d177b56b1637676973d4f7e463547a5088bed18/VisionDepth3D_Method.md
- First published 2025-01-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/VisionDepth/VisionDepth3D)
- Also called: 2d to 3d stereo, depth image based rendering

## When to use

2D to stereo 3D conversion of video or stills.

## Decide

Use two warps together; neither alone handles both smooth disparity and foreground ordering.

## Inputs

Frame, aligned depth map, disparity shaping settings.

## Method

Smooth depth over time and normalize by percentiles; shape disparity with subject-relative masks; warp each eye by a per-pixel shift with grid_sample; forward-warp far to near; blend forward pixels where valid; protect contours, fill holes, and set a floating window at frame edges.

## Expected artifact

Side-by-side or VR180 stereo frames.

## Check

View in a stereo viewer for edge tearing and shimmer; compare hole area before and after repair.

## Failure clue

Halos around subjects or breathing depth between frames.

## Provenance

repo:visiondepth/visiondepth3d VisionDepth3D_Method.md

## Links

- part of [VisionDepth3D](../repo/visiondepth--visiondepth3d.md) (`repo:visiondepth/visiondepth3d`): method:synthesize-stereo-from-depth-with-validity-masked-forward-warp provenance names 'visiondepth visiondepth3d'
