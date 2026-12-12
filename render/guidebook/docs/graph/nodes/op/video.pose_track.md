# video.pose_track

Render Box operation · `op:video.pose_track`

Markerless motion capture from a filmed person (worker/pose_track.py): MediaPipe's Pose Landmarker (model full, or lite) and Face Landmarker, open Apache-2.0 models on CPU, one person; no SMPL or InsightFace model.

- Source: ops.py (OPS['video.pose_track'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: body landmarks, skeleton tracking, video.pose_track, 骨骼跟踪

## Guidance

Markerless motion capture from a filmed person (worker/pose_track.py): MediaPipe's Pose Landmarker (model full, or lite) and Face Landmarker, open Apache-2.0 models on CPU, one person; no SMPL or InsightFace model. track is both (default), body or face; at most max_seconds (default 60) at the clip's rate or fps. Body: the 33 landmarks, low-passed at smooth_hz (default 6, 0 off), become a CMU-named skeleton (Hips, LowerBack, Spine, Spine1, Neck, Head, shoulders, arms, forearms, hands, legs, feet, toes) whose bones turn as the person's do, twist included, from a T pose of the clip's own bone lengths; the root stands on its lowest foot, and travel image (default) moves it across and into the picture from the body's size and place in the frame (a still camera of horizontal field of view hfov_deg, default 60; in_place keeps it still). Writes out/<name>.bvh (name default track; motion.retarget's source, its cmu bone map found by itself), out/motion.json (render.motion.v1: score it with measure.motion), out/landmarks.json (render.pose_track.v1, every frame as read). Face: the 52 ARKit blendshape scores each frame as out/face.json (render.face_curves.v1, face.from_audio's schema: face-derive and puppet.render read it). out/report.json gives the frames with a body and a face, the bone lengths, the travel and jerk, skate and penetration. Fingers are not tracked; a jump is not lifted. A clip where nobody is found writes only the report, saying so. An image without the pose models refuses NOT_IN_IMAGE. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world source. Kept in a world, its outputs are source that people and agents go on editing; a merge merges them by unit or by line. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [face_landmarker.task](../tool/face-landmarker-task.md) (`tool:face-landmarker-task`): ops.py row video.pose_track: its guidance names Face Landmarker
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): ops.py row video.pose_track: its guidance names MediaPipe
- uses [pose_landmarker_full.task](../tool/pose-landmarker-full-task.md) (`tool:pose-landmarker-full-task`): ops.py row video.pose_track: its guidance names Pose Landmarker
- uses [pose_landmarker_lite.task](../tool/pose-landmarker-lite-task.md) (`tool:pose-landmarker-lite-task`): ops.py row video.pose_track: its guidance names Pose Landmarker

## Linked from

- [Draw motion diagrams on the start image](../method/draw-motion-diagrams-on-the-start-image.md) (`method:draw-motion-diagrams-on-the-start-image`) uses this
- [BlendCap](../repo/arcomade--blendcap.md) (`repo:arcomade/blendcap`) alternative to this
- [FreeMoCap](../repo/freemocap--freemocap.md) (`repo:freemocap/freemocap`) alternative to this
- [ComfyUI-InstantHMR](../repo/jtydhr88--comfyui-instanthmr.md) (`repo:jtydhr88/comfyui-instanthmr`) alternative to this
- [MoCapAnything](../repo/phongdaot--mocapanything.md) (`repo:phongdaot/mocapanything`) alternative to this
- [SMPLest-X](../repo/wqyin--smplest-x.md) (`repo:wqyin/smplest-x`) alternative to this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MediaPipe Pose Landmarker video and world coordinates](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker/python) · Reviewed 2026-12-12 · video.pose_track uses the full or lite pose model. Its 33 tracked landmarks are converted to skeleton motion. Set fps, smooth_hz, travel and hfov_deg with the source shot in mind.
  **Limit** · The worker fills missing observations and filters the motion. Hip-relative estimates and a field-of-view assumption cannot establish a calibrated world trajectory.
- [BlazePose on-device body pose tracking](https://arxiv.org/abs/2006.10204) · Reviewed 2026-12-12 · video.pose_track uses the 33-landmark pose representation described by BlazePose as an input to local skeletal conversion.
  **Limit** · The original tracking paper does not evaluate the worker’s BVH conversion, smoothing or subject travel.
