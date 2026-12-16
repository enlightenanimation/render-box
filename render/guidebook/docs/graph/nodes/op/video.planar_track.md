# video.planar_track

Render Box operation · `op:video.planar_track`

Follows one flat surface (a screen, a sign, a poster, a wall) through a clip of at most 600 frames with OpenCV (Apache-2.0) on CPU, no trained weights.

- Source: ops.py (OPS['video.planar_track'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: planar tracker, screen replacement track, video.planar_track, 平面跟踪

## Guidance

Follows one flat surface (a screen, a sign, a poster, a wall) through a clip of at most 600 frames with OpenCV (Apache-2.0) on CPU, no trained weights. quad is the surface's four corners on ref_frame (default 0), each 'x,y' in pixels, clockwise from the top left. Writes out/track.json: for every frame the four corners, the 3x3 matrix from the reference frame to it (row by row) and the points it was fitted to; and out/check.png, the first, reference and last frames with the quad drawn, to look at. feature_region says where points are taken: ring (default), a band around the quad, for a screen whose picture changes or will be replaced; inside, for a printed surface; both. model is the motion fitted: homography (default, a surface seen in perspective), affine, similarity or translation, each steadier than the one before when the surface barely turns. Each end of the clip is tracked home again from fresh points, and drift_px is how far the marked quad's farthest corner lands from where it was marked: over max_drift_px (default 1.5) the call fails with the numbers, and so does a frame that keeps fewer than 12 points (the surface left the frame, was covered or blurred). The track is the motion only: video.corner_pin lays a picture or a clip on it, and a page or a Blender scene can place one from the corners. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for following one flat surface. Not for a full camera solve: use video.camera_solve.

## Choice

- Best for: following one flat surface
- Not for: a full camera solve
- Instead: `video.camera_solve`
- Costs: cpu on cpu, start 45.0 s, 0.1 s per frame (estimate)
- Limits: Follows one flat surface (a screen, a sign, a poster, a wall) through a clip of at most 600 frames with OpenCV (Apache-2; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['video.planar_track'] guidance
- Evidence (costs, estimate): design estimate, not a live call: two Lucas-Kanade passes and one RANSAC fit a frame at 1080p, each end of the clip tracked twice
- Evidence (limits, row): ops.py OPS['video.planar_track'] params and guidance
- Evidence (instead, row): ops.py OPS['video.camera_solve'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row video.planar_track: writes out/track.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row video.planar_track: writes out/check.png
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row video.planar_track: its guidance names Blender
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): ops.py row video.planar_track: its guidance names OpenCV

## Linked from

- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-detect-track-depth](../skill/render-box-detect-track-depth.md) (`skill:render-box-detect-track-depth`) uses this
- [render-box-screen-or-sign-replacement](../skill/render-box-screen-or-sign-replacement.md) (`skill:render-box-screen-or-sign-replacement`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [OpenCV Lucas-Kanade optical flow](https://docs.opencv.org/4.x/dc/d6b/group__video__track.html) · Reviewed 2026-12-13 · video.planar_track follows corner points with pyramidal Lucas-Kanade, keeps those that track back within half a pixel, and fits a homography with RANSAC each frame.
  **Limit** · Points need texture and small motion between frames. A covered, blurred or reflective surface loses them; the worker fails under 12 points or past max_drift_px, and it measures the surface without compositing on it.
