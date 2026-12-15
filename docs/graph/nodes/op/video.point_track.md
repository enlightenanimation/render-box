# video.point_track

Render Box operation · `op:video.point_track`

Follows chosen points through frames, in numpy on CPU: a 2D point tracker for pinning drawn lines, effects, labels or a toon element to something in footage.

- Source: ops.py (OPS['video.point_track'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: video.point_track, 视频特征点跟踪

## Guidance

Follows chosen points through frames, in numpy on CPU: a 2D point tracker for pinning drawn lines, effects, labels or a toon element to something in footage. frames names 2 to 120 pictures of one size, in order (cut them with video.frames). points lists x then y of 1 to 64 points in px of the first frame: pick corners and textured spots, not flat wall or sky. Each frame the patch round a point (patch px square, odd, default 21) is found in the next frame within search px each way (default 16; raise it for fast motion) by normalised cross-correlation, to a fraction of a pixel. A point whose best score falls under min_score (default 0.6), or whose search leaves the picture, is lost from then on. The patch is taken afresh each frame, so a long track can drift a little: track again from a later frame where it matters. Writes out/tracks.json (each point's place and score every frame, null once lost, and lost_at). For a surface that bends (cloth, paper, skin, a flag), lay the points as a grid row by row and give mesh [columns, rows]: a point not found, or stepping unlike its neighbours, is placed by their step, so the grid stays whole through folds and short hides (placed_by_mesh names those frames). dense true (no points) gives the dense optical flow of the whole clip instead: every pixel between each frame and the next, coarse to fine (a pyramid of halved pictures, Lucas-Kanade over a 9 px window, four warps a level), worked at width px (default 480; never above the source) and given in source px, with the backward flow read back to mark the pixels it can be trusted on (an occluded, out-of-frame or flat pixel does not agree). Writes out/flow.json (each frame pair's median, 95th percentile and mean motion over the agreeing pixels, and the share that agree) and out/flow.npz (flow: frame pairs x field height x field width x [dx, dy, agrees], float16) for retiming, motion blur, a paint pass held to footage or a cut finder. For a flat surface use video.planar_track; for people, video.pose_track. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for 2D points pinned to footage. Not for flat surfaces: use video.planar_track.

## Choice

- Best for: 2D points pinned to footage
- Not for: flat surfaces
- Instead: `video.planar_track`
- Costs: cpu on cpu, start 45.0 s, 3 s per image (estimate)
- Limits: frames names 2 to 120 pictures of one size, in order (cut them with video; points lists x then y of 1 to 64 points in px of the first frame; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1200 s
- Evidence (best_for, row): ops.py OPS['video.point_track'] guidance
- Evidence (costs, estimate): design estimate, not a live call: 32 points through 120 frames at 1080p
- Evidence (limits, row): ops.py OPS['video.point_track'] params and guidance
- Evidence (instead, row): ops.py OPS['video.planar_track'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row video.point_track: writes out/tracks.json
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row video.point_track: its guidance names numpy

## Linked from

- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Template matching by normalised cross-correlation](https://en.wikipedia.org/wiki/Template_matching) · Reviewed 2026-12-14 · video.point_track finds each point's patch in the next frame by normalised cross-correlation with a parabola fit for a sub-pixel place, the method of a compositor's point tracker; the code is Render Box's own numpy.
  **Limit** · A patch matched frame to frame drifts over long tracks and cannot follow a point through occlusion, large rotation or scale change.
