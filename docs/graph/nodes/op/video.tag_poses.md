# video.tag_poses

Render Box operation · `op:video.tag_poses`

Tracks printed AprilTags (36h11) through a video in 6-DoF: a door's, drawer's or arm link's motion for a digital twin or a system fit, an object's path for physics.fit (OpenCV square PnP on CPU).

- Source: ops.py (OPS['video.tag_poses'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: video.tag_poses, 视频姿态标签标注

## Guidance

Tracks printed AprilTags (36h11) through a video in 6-DoF: a door's, drawer's or arm link's motion for a digital twin or a system fit, an object's path for physics.fit (OpenCV square PnP on CPU). camera is a .json {fx, fy, cx, cy} in pixels (video.camera_solve gives it), size_m the tag's black square, fps (15) and max_seconds (120) the frames read. world_tag writes every pose in that fixed tag's frame, else the camera's. pairs lists tag ids two by two [a, b, ...] and measures each pair's relative angle and distance per frame: a hinge's angle series, a slide's travel. Writes out/cache/tracks.json (render.tracks.v1, one track per tag), out/tags.json (seen_share, reprojection_px_median, pair series and ranges), out/report.json. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for 6-DoF AprilTag poses through a clip. Not for markerless people: use video.pose_track.

## Choice

- Best for: 6-DoF AprilTag poses through a clip
- Not for: markerless people
- Instead: `video.pose_track`
- Costs: cpu on cpu, start 45.0 s, 20.0 s per call (estimate)
- Limits: wall 900 s
- Evidence (best_for, row): ops.py OPS['video.tag_poses'] guidance
- Evidence (costs, estimate): estimate: AprilTag detection and a square PnP per frame, about 50 ms a frame at 1080p on one core
- Evidence (limits, row): ops.py OPS['video.tag_poses'] params and guidance
- Evidence (instead, row): ops.py OPS['video.pose_track'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row video.tag_poses: writes out/cache/tracks.json
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): ops.py row video.tag_poses: its guidance names OpenCV

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Olson, AprilTag: A robust and flexible visual fiducial system (2011)](https://doi.org/10.1109/ICRA.2011.5979561) · Reviewed 2026-12-14 · video.tag_poses reads 36h11 AprilTags, the family this paper defines, and reports how often each tag was seen.
  **Limit** · Small, blurred or glancing tags drop out or jitter; seen_share and reprojection_px_median show it per tag.
- [Collins and Bartoli, Infinitesimal plane-based pose estimation (2014)](https://doi.org/10.1007/s11263-014-0725-5) · Reviewed 2026-12-14 · Each tag's pose comes from OpenCV's IPPE square solver, this paper's method for a planar square of known size.
  **Limit** · A planar square has a two-fold pose ambiguity when seen nearly face-on from afar; the solver picks the lower reprojection error, which can flip between frames.
