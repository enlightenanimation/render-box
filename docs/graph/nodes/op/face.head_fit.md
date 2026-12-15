# face.head_fit

Render Box operation · `op:face.head_fit`

A 3D face mesh and the head's pose from one picture (image: png, jpg, webp) or a clip (video, at most max_seconds, default 10) with MediaPipe's Face Landmarker (Apache-2.0, 3.7 MB, CPU), one face (worker/head_fit.py).

- Source: ops.py (OPS['face.head_fit'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: face mesh, face.head_fit, head pose, 头部姿态拟合

## Guidance

A 3D face mesh and the head's pose from one picture (image: png, jpg, webp) or a clip (video, at most max_seconds, default 10) with MediaPipe's Face Landmarker (Apache-2.0, 3.7 MB, CPU), one face (worker/head_fit.py). Writes out/head.obj (the 478-point face mesh of the first picture with a face, MediaPipe's canonical triangles, in picture pixels: x right, y up, z toward the camera) and out/fit.json (render.head_fit.v1: every picture's 4x4 transformation matrix placing the canonical face model, in centimetres, in the camera's space, so a 3D head or mask can follow the shot; the mesh picture's landmarks and its 52 ARKit blendshape scores). The face surface only: the back of the head and the hair are not fitted, because the open whole-head models (FLAME, the Basel Face Model) are non-commercial. A source with no face writes only fit.json, saying so. For a moving body use video.pose_track; for face curves over a clip, its track face. An image without the face model refuses NOT_IN_IMAGE. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world source. Save only editable source selected for reuse. Merge text by unit or line. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a face mesh and head pose from one picture or clip. Not for whole-body poses: use video.pose_track.

## Choice

- Best for: a face mesh and head pose from one picture or clip
- Not for: whole-body poses
- Instead: `video.pose_track`
- Costs: cpu on cpu, start 45.0 s, 0.6 s per input_second (estimate)
- Limits: wall 900 s
- Evidence (best_for, row): ops.py OPS['face.head_fit'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['face.head_fit'] params and guidance
- Evidence (instead, row): ops.py OPS['video.pose_track'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [face_landmarker.task](../tool/face-landmarker-task.md) (`tool:face-landmarker-task`): ops.py row face.head_fit: its guidance names Face Landmarker
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): ops.py row face.head_fit: its guidance names MediaPipe

## Linked from

- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MediaPipe Face Landmarker guide](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker) · Reviewed 2026-12-14 · face.head_fit returns the Face Landmarker's 478-point face mesh and its 4x4 head pose matrix for a picture or for each frame of a clip read in order.
  **Limit** · The landmarks and pose come from MediaPipe's model, which estimates a face it can see. It does not measure true depth, and a mirrored picture swaps left and right.
