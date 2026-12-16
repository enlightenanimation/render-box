# track.ground

Render Box operation · `op:track.ground`

Puts tracked people from a video onto the floor in metres: where each one walked, how fast and how far, for a crowd made from a real place or a check of a crowd.run against footage (a plane homography in NumPy, on CPU).

- Source: ops.py (OPS['track.ground'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: track.ground, 地面轨迹追踪

## Guidance

Puts tracked people from a video onto the floor in metres: where each one walked, how fast and how far, for a crowd made from a real place or a check of a crowd.run against footage (a plane homography in NumPy, on CPU). people is video.people_track's people.json; ground is a .json {"image_points": [[u, v], ...], "ground_points": [[x, y], ...]} of at least four floor marks seen in the frame. A person stands on the midpoint of their feet keypoints scoring at least point_min (0.3), else the bottom centre of their box; gaps up to max_gap_s (1) are filled, tracks shorter than min_frames (5) dropped, smooth (3) frames averaged. Writes out/cache/tracks.json (render.tracks.v1, group people, yaw along the walk) for crowd.run, previs and matte, and out/metrics.json (reprojection_rms_m, per person speed, distance, filled_share). State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for tracked people placed on the floor in metres. Not for tracking the people: use video.people_track.

## Choice

- Best for: tracked people placed on the floor in metres
- Not for: tracking the people
- Instead: `video.people_track`
- Costs: cpu on cpu, start 45.0 s, 2.0 s per call (estimate)
- Limits: gaps up to max_gap_s (1) are filled, tracks shorter than min_frames (5) dropped, smooth (3) frames averaged; wall 600 s
- Evidence (best_for, row): ops.py OPS['track.ground'] guidance
- Evidence (costs, estimate): estimate: a homography and a pass over the tracked people, under a second
- Evidence (limits, row): ops.py OPS['track.ground'] params and guidance
- Evidence (instead, row): ops.py OPS['video.people_track'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row track.ground: writes out/cache/tracks.json
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row track.ground: its guidance names numpy

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Hartley and Zisserman, Multiple View Geometry in Computer Vision (2004)](https://doi.org/10.1017/CBO9780511811685) · Reviewed 2026-12-14 · track.ground maps image points to the floor with the plane homography the book estimates by the direct linear transform from four or more correspondences.
  **Limit** · Only points on the floor plane map correctly; a foot hidden behind someone falls back to the box bottom, which lifts or shifts the point on slopes and stairs.
- [Hartley, In defense of the eight-point algorithm (1997)](https://doi.org/10.1109/34.601246) · Reviewed 2026-12-14 · track.ground normalises the points before the linear solve as this paper shows, so pixel and metre scales do not spoil the estimate; reprojection_rms_m reports the fit.
  **Limit** · Normalisation does not fix badly placed marks: four marks bunched in one corner extrapolate poorly across the rest of the floor.
