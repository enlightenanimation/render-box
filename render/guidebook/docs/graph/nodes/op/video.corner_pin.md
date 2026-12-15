# video.corner_pin

Render Box operation · `op:video.corner_pin`

Lays a picture or a clip on the flat surface video.planar_track followed (a screen replaced, a poster on a wall, a logo on a sign), with OpenCV on CPU.

- Source: ops.py (OPS['video.corner_pin'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: corner pin, screen insert, video.corner_pin, 边角定位
- 'corner pin' also names, in rank order: `skill:render-box-screen-or-sign-replacement`
- 'screen insert' also names, in rank order: `skill:render-box-screen-or-sign-replacement`

## Guidance

Lays a picture or a clip on the flat surface video.planar_track followed (a screen replaced, a poster on a wall, a logo on a sign), with OpenCV on CPU. video is the plate that was tracked, track its out/track.json, insert a PNG, JPEG, WebP, BMP or TIFF (alpha kept) or a video, played from its first frame and holding its last if it is shorter. fit: cover (default) cuts the insert to the surface's shape on the reference frame, contain pads it with clear pixels, stretch fills the quad whatever its shape. feather (default 1) softens the edge inward by that many pixels; opacity defaults to 1. Writes out/pinned.mp4 with the plate's sound, out/pin.json and out/check.png, the first, reference and last frames to look at. The last frame of the written file is read back and compared with the planned picture inside the quad: over 16 levels the call fails. This is the warp and the blend only, in display values: nothing passes in front of the insert, so a hand or a pole crossing the surface is covered (matte it and lay it back over), and there is no motion blur, reflection, grain or black lift match. crf defaults to 16 for H.264; an image without libx264 writes out/pinned.webm. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for laying a picture on a tracked flat surface. Not for tracking it: use video.planar_track.

## Choice

- Best for: laying a picture on a tracked flat surface
- Not for: tracking it
- Instead: `video.planar_track`
- Costs: cpu on cpu, start 45.0 s, 0.15 s per frame (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['video.corner_pin'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one perspective warp and blend a 1080p frame, piped to libx264
- Evidence (limits, row): ops.py OPS['video.corner_pin'] params and guidance
- Evidence (instead, row): ops.py OPS['video.planar_track'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): ops.py row video.corner_pin: its guidance names OpenCV

## Linked from

- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-detect-track-depth](../skill/render-box-detect-track-depth.md) (`skill:render-box-detect-track-depth`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-or-sign-replacement](../skill/render-box-screen-or-sign-replacement.md) (`skill:render-box-screen-or-sign-replacement`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [OpenCV geometric image transformations](https://docs.opencv.org/4.x/da/d54/group__imgproc__transform.html) · Reviewed 2026-12-13 · video.corner_pin maps the insert's corners to each frame's tracked quad with getPerspectiveTransform and warpPerspective, then reads the encoded last frame back.
  **Limit** · A perspective warp places the picture and nothing else. The worker does not handle occlusion, motion blur, reflections or grain, and blends in display values.
