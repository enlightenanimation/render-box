# image.camera_pose

Render Box operation · `op:image.camera_pose`

Finds where a camera stood from four or more points whose scene places are known, with PoseLib's LO-RANSAC absolute pose solver (BSD-3-Clause).

- Source: ops.py (OPS['image.camera_pose'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: camera pose from points, image.camera_pose, solve pnp, 相机位姿解算

## Guidance

Finds where a camera stood from four or more points whose scene places are known, with PoseLib's LO-RANSAC absolute pose solver (BSD-3-Clause). points is a JSON file: camera {model PINHOLE (fx, fy, cx, cy) or SIMPLE_PINHOLE (f, cx, cy), width, height}, points2d [[x, y]...] in pixels and points3d [[x, y, z]...] in metres. Writes out/pose.json: rotation, translation and camera centre (x_camera = rotation @ x_scene + translation, +z forward, y down), the quaternion, the inliers, the outliers by index and the reprojection error in pixels, measured by projecting every point again. Refused when fewer than four points agree within ransac_px (default 4) or the inliers' median error is over max_error (default 2). Best for a camera on one hard plate from surveyed marks (a box of known size, tracking markers, a floor grid) before a 3D insert, or for checking a solved frame. Not for a whole moving shot: use video.camera_solve; not for a flat screen or sign insert: use image.perspective. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a camera's place from points of known position. Not for a camera from one photo alone: use image.calibrate.

## Choice

- Best for: a camera's place from points of known position
- Not for: a camera from one photo alone
- Instead: `image.calibrate`
- Costs: cpu on cpu, start 45.0 s, 0.2 s per image (estimate)
- Limits: wall 300 s
- Evidence (best_for, row): ops.py OPS['image.camera_pose'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['image.camera_pose'] params and guidance
- Evidence (instead, row): ops.py OPS['image.calibrate'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row image.camera_pose: writes out/pose.json
- uses [poselib](../tool/poselib.md) (`tool:poselib`): ops.py row image.camera_pose: its guidance names poselib

## Linked from

- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [poselib](../tool/poselib.md) (`tool:poselib`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [PoseLib README](https://github.com/PoseLib/PoseLib) · Reviewed 2026-12-14 · image.camera_pose: minimal solvers for calibrated pose estimation; BSD-3-Clause
  **Limit** · Fewer than four agreeing points is refused.
- [up2p issue](https://github.com/PoseLib/PoseLib/issues/7) · Reviewed 2026-12-14 · image.camera_pose: gravity solvers assume a particular axis; synthetic tests failed with another
  **Limit** · Fewer than four agreeing points is refused.
- [Is PoseLib RANSAC the same as COLMAP RANSAC?](https://github.com/PoseLib/PoseLib/issues/66) · Reviewed 2026-12-14 · image.camera_pose: a user's compatibility question
  **Limit** · Fewer than four agreeing points is refused.
