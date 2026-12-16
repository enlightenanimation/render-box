# image.match

Render Box operation · `op:image.match`

The points two pictures share, with LightGlue (ETH Zurich and Microsoft) pairing DISK keypoints (EPFL) through kornia: code and weights Apache-2.0, 0.05 GB pulled on demand as the set lightglue-disk.

- Source: ops.py (OPS['image.match'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: feature matching, image.match, 图像特征匹配

## Guidance

The points two pictures share, with LightGlue (ETH Zurich and Microsoft) pairing DISK keypoints (EPFL) through kornia: code and weights Apache-2.0, 0.05 GB pulled on demand as the set lightglue-disk. image_a and image_b are .png, .jpg, .webp or .tif from 32 px on the short side to 40 megapixels, read at long_side px (default 1024); max_points keypoints each (default 2048). Pairs under min_confidence (default 0.2) are dropped; a MAGSAC fit then keeps the pairs one geometry explains: model homography (default: a flat surface or a camera that only turns), fundamental (any rigid scene seen from two places) or none. Writes out/matches.json (render.match.v1: every pair in each picture's own pixels with its confidence and inlier flag, the 3x3 matrix, inliers, inlier_share and, for a homography, the inliers' median error in px) and out/matches.png, the two pictures side by side with the 300 surest pairs drawn, green inliers and red outliers. Refused when fewer pairs than the model needs reach the confidence. Answers WEIGHTS_NOT_MIRRORED:lightglue-disk until the set is mirrored. Best for registering a plate to a reference, a sign or poster insert across a cut, or checking two renders show the same place. Not for tracking points through a whole shot: use video.point_track; not for a camera from surveyed marks: use image.camera_pose. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for the points two pictures share. Not for tracking points through a video: use video.point_track.

## Choice

- Best for: the points two pictures share
- Not for: tracking points through a video
- Instead: `video.point_track`
- Costs: cpu on cpu, start 45.0 s, 20 s per call (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['image.match'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['image.match'] params and guidance
- Evidence (instead, row): ops.py OPS['video.point_track'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row image.match: writes out/matches.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row image.match: writes out/matches.png
- uses [kornia](../tool/kornia.md) (`tool:kornia`): ops.py row image.match: its guidance names kornia

## Linked from

- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [LightGlue README](https://github.com/cvg/LightGlue) · Reviewed 2026-12-14 · image.match: sparse matcher with adaptive depth and width; weights for SuperPoint, DISK, ALIKED, SIFT; depth_confidence, width_confidence and filter_threshold settings
  **Limit** · Speed follows the number of keypoints, not the picture's resolution: max_points sets the cost.
- [LightGlue: Local Feature Matching at Light Speed](https://arxiv.org/abs/2306.13643) · Reviewed 2026-12-14 · image.match: accuracy and speed against SuperGlue and classic matching on homography and pose benchmarks
  **Limit** · Speed follows the number of keypoints, not the picture's resolution: max_points sets the cost.
- [Slow LightGlue at 1,7s](https://github.com/cvg/LightGlue/issues/151) · Reviewed 2026-12-14 · image.match: a user's slow call on 5472x3648 pictures; reply: speed follows keypoint count and descriptor size, not resolution
  **Limit** · Speed follows the number of keypoints, not the picture's resolution: max_points sets the cost.
