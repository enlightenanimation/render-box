# splat.camera_path

Render Box operation · `op:splat.camera_path`

Plans a camera move for a Gaussian splat scene (splat.train's out/splats.ply, image.lift_to_splat's, or any 3D Gaussian splatting PLY, binary or ASCII) and checks it against the capture.

- Source: ops.py (OPS['splat.camera_path'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: splat.camera_path, 高斯泼溅相机路径

## Guidance

Plans a camera move for a Gaussian splat scene (splat.train's out/splats.ply, image.lift_to_splat's, or any 3D Gaussian splatting PLY, binary or ASCII) and checks it against the capture. The scene's centre is the opacity-weighted median of its splats over 10% opaque, its radius the 80th percentile of their distance from it. path: orbit (default; distance radii out, default 2, elevation radii up, default 0.3, through arc_deg, default 360, which loops without a seam), dolly (one radius sideways past the centre), push_in (40% of the way in) or follow (rides the capture cameras, smoothed and evenly paced, looking where they looked). cameras is video.camera_solve's out/cameras.json: with it the moves start from the capture's side and two more checks run, near_capture (the farthest a frame strays from its nearest capture camera, in radii, at most max_offset, default 0.5) and facing_capture (at most 45 degrees from that camera's view), because splats smear away from the views they were trained on. Always: framed (at least half the scene in frame on every frame, for focal_mm on a 36 mm sensor, default 35, at width x height, default 1920x1080) and smooth. seconds default 6, fps 24. Writes out/path.json (render.splat_path.v1), out/camera_path.py (blender.render's script, with the same .ply in its splats: it keys the camera splat_path on every frame and sets the frame range, rate and size) and out/report.json (checks, verdict). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for planning camera moves through splats. Not for proxy geometry: use splat.proxy.

## Choice

- Best for: planning camera moves through splats
- Not for: proxy geometry
- Instead: `splat.proxy`
- Costs: cpu on cpu, start 45.0 s, 4 s per call (estimate)
- Limits: with it the moves start from the capture's side and two more checks run, near_capture (the farthest a frame strays from its nearest capture ; 5) and facing_capture (at most 45 degrees from that camera's view), because splats smear away from the views they were trained on; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['splat.camera_path'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one numpy pass over the splats and the frames
- Evidence (limits, row): ops.py OPS['splat.camera_path'] params and guidance
- Evidence (instead, row): ops.py OPS['splat.proxy'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this
- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [3D Gaussian Splatting for Real-Time Radiance Field Rendering (Kerbl et al., 2023)](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/) · Reviewed 2026-12-14 · splat.camera_path reads the paper's PLY layout (positions and logit opacity) and keeps new views near the trained ones, since the method's quality falls away from them.
  **Limit** · The checks measure distance and angle to the capture cameras and the share of splats in frame; they do not render the splats, so a path that passes can still show floaters a render would reveal.
