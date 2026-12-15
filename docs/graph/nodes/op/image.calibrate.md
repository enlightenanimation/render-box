# image.calibrate

Render Box operation · `op:image.calibrate`

A camera's focal length, roll and pitch from one photograph, with GeoCalib (ETH Zurich, code Apache-2.0, weights CC-BY-4.0, 0.12 GB pulled on demand as the set geocalib-pinhole; credit ETH Zurich where its numbers are published).

- Source: ops.py (OPS['image.calibrate'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.calibrate, single-image camera calibration, 单张照片相机标定

## Guidance

A camera's focal length, roll and pitch from one photograph, with GeoCalib (ETH Zurich, code Apache-2.0, weights CC-BY-4.0, 0.12 GB pulled on demand as the set geocalib-pinhole; credit ETH Zurich where its numbers are published). A network reads the picture's up directions and latitudes everywhere and a least-squares solve fits a pinhole camera and gravity to them, so no straight lines are marked. image is a .png, .jpg, .webp or .tif from 64 px on its short side to 40 megapixels, read at 320 px. focal_px gives a known focal length in the picture's pixels (from the lens and sensor) and the solve then fits roll and pitch alone. Writes out/calibration.json in image.perspective's terms: horizon_y_at_left_and_right, roll_deg (positive when the horizon's right end is lower), pitch_deg (positive looks down), focal_px, fov_x_deg, fov_y_deg, uncertainty (one standard deviation for roll, pitch and focal), and gravity_camera; and out/horizon.png, the picture with its horizon drawn in red. On a synthetic room it found roll within 0.2 and pitch within 0.7 degrees, and the focal length within 4 % on tilted views but 22 % off on a level, wide-open view, where perspective says little about the lens: give focal_px when it is known. It assumes the lens axis at the middle, square pixels and no lens distortion, so undistort wide-angle footage first, and a cropped or rotated picture breaks the first. Give fov_x_deg to image.geometry and the pitch, roll and focal length to blender.render or matte.render's camera. Answers WEIGHTS_NOT_MIRRORED:geocalib-pinhole until the set is mirrored. Best for matching a CG camera to a single photograph or plate frame with no marked lines. Not for a moving shot: use video.camera_solve. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for focal length, roll and pitch from one photograph. Not for a camera solved through a moving shot: use video.camera_solve.

## Choice

- Best for: focal length, roll and pitch from one photograph
- Not for: a camera solved through a moving shot
- Instead: `video.camera_solve`
- Costs: cpu on cpu, start 45.0 s, 18 s per call (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['image.calibrate'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['image.calibrate'] params and guidance
- Evidence (instead, row): ops.py OPS['video.camera_solve'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row image.calibrate: writes out/calibration.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row image.calibrate: writes out/horizon.png
- uses [geocalib](../tool/geocalib.md) (`tool:geocalib`): ops.py row image.calibrate: its guidance names geocalib

## Linked from

- [render-box-environment-and-diorama](../skill/render-box-environment-and-diorama.md) (`skill:render-box-environment-and-diorama`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [GeoCalib README](https://github.com/cvg/GeoCalib) · Reviewed 2026-12-14 · image.calibrate: single-image intrinsics and gravity by optimisation plus learning; ECCV 2024
  **Limit** · The principal point is not estimated.
- [Intrinsic format?](https://github.com/cvg/GeoCalib/issues/3) · Reviewed 2026-12-14 · image.calibrate: principal point assumed at the centre; distortion depends on the chosen model
  **Limit** · The principal point is not estimated.
- [Using a custom checkpoint in inference](https://github.com/cvg/GeoCalib/issues/14) · Reviewed 2026-12-14 · image.calibrate: only original weights supported at first; the author added loading custom ones
  **Limit** · The principal point is not estimated.
