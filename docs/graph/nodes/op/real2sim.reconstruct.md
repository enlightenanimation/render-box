# real2sim.reconstruct

Render Box operation · `op:real2sim.reconstruct`

A filmed room as a metric reference world (World v0), on CPU in a few seconds: it joins what other ops measured.

- Source: ops.py (OPS['real2sim.reconstruct'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: real to simulation, real2sim.reconstruct, scene reconstruction, 场景重建

## Guidance

A filmed room as a metric reference world (World v0), on CPU in a few seconds: it joins what other ops measured. Run video.camera_solve on the plate, image.geometry (metric depth) on the chosen pictures (2 to 32 solved frames, spread along the plate; give it fov_x_deg from the solve's lens, 2 atan(width / 2 fx)), and image.segment or video.segment for each object's masks, then name them here: cameras and points are camera_solve's out/cameras.json and out/points.ply; frames the pictures, geometry each one's out/geometry.npz and indices each one's frame index in the solve, three lists in the same order; objects (optional) a .json {"objects": [{"name", "masks": {picture: mask.png}}]} (at most 8). The scale: each picture's ratio is the median of image.geometry's depth over the solve's at the solve's own points it sees (at least min_pairs, 20), and the world's scale is the ratios' median; every depth is then aligned to it. image.geometry's metric scale is a learned guess (with the model it used until 14 Dec 2026, two TUM office plates with motion-capture cameras gave a world 10 to 14 per cent off). To fix the metres, put an AprilTag (36h11, printed at a size you measure) in the room and give its side, the black square's outer edge, as tag_size_m (and tag_id when more than one tag shows): its corners, found in every picture and triangulated from the solve's cameras, set the scale (a 0.5 m tag about 25 to 30 px wide in three 160x120 pictures: 0.6 per cent off on a local run, 10 Dec 2026, and 1.8 per cent on the hosted engine with the depth 15 per cent high, where depth alone was 15 per cent off, 12 Dec 2026; a larger tag in the picture does better), and the depths' own reading stays beside it as depth_scale; fewer than two pictures showing it fails REAL2SIM_UNRELIABLE. Without a tag, check a size you know (a door, a table) before trusting the metres. A solve with a wrong focal shows as disagreeing pictures: 0.27 spread on a TUM plate solved at 47.6 degrees for its true 61.7. Writes out/world/ for world_create: world.json (render.real2sim.world.v1: scale, each frame's picture, aligned depth, masks, lens at its size and OpenCV w2c in metres), cameras.json (the solve made metric), frames/, depth/NNNN.npz (depth, float32 m, 0 where none), masks/<object>/, reference/points.ply (every picture's depth back-projected, a voxel_m grid, 0.01 m, outliers left out) and reference/objects/<object>.ply; out/report.json; out/metrics.json (studio.report.v1). Blockers: scale_spread (the farthest picture's ratio from the scale, over the scale, max_scale_spread 0.15), frames_scaled (at least 2) and depth_error (the aligned depth's median relative error at the solve's points, max_depth_error 0.1); warning: the lens's k1 above 0.05 (undistort the plate first). A failed blocker writes everything, then fails REAL2SIM_UNRELIABLE naming it, as does a solve no picture's depth can scale (fewer than min_pairs shared points); a picture that is not a solved frame, or a depth or mask of another size, fails the call with the reason. Next: build the scene in a Blender session, render it with passes: true from these cameras, and measure it with measure.xray. State: world source. Save only editable source selected for reuse. Merge text by unit or line. Best for a filmed room as a metric reference world. Not for a plate's camera alone: use video.camera_solve.

## Choice

- Best for: a filmed room as a metric reference world
- Not for: a plate's camera alone
- Instead: `video.camera_solve`
- Costs: cpu on cpu, start 45.0 s, 3.0 s per call (estimate)
- Limits: geometry (metric depth) on the chosen pictures (2 to 32 solved frames, spread along the plate; png}}]} (at most 8); wall 900 s
- Evidence (best_for, row): ops.py OPS['real2sim.reconstruct'] guidance
- Evidence (costs, estimate): estimate from GCE bench runs, 10 Dec 2026, not yet metered live: three 160x120 frames of the bake's synthetic room in 1.3 s on an n2-standard-8 (1 s of it Open3
- Evidence (limits, row): ops.py OPS['real2sim.reconstruct'] params and guidance
- Evidence (instead, row): ops.py OPS['video.camera_solve'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row real2sim.reconstruct: its guidance names Blender
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): ops.py row real2sim.reconstruct: its guidance names OpenCV

## Linked from

- [render-box-benchmark-environments](../skill/render-box-benchmark-environments.md) (`skill:render-box-benchmark-environments`) uses this
- [render-box-benchmark-task-with-verifier](../skill/render-box-benchmark-task-with-verifier.md) (`skill:render-box-benchmark-task-with-verifier`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-museum-object-study](../skill/render-box-museum-object-study.md) (`skill:render-box-museum-object-study`) uses this
- [render-box-real-to-sim-reconstruction](../skill/render-box-real-to-sim-reconstruction.md) (`skill:render-box-real-to-sim-reconstruction`) uses this
- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`) uses this
- [render-box-real2sim](../skill/render-box-real2sim.md) (`skill:render-box-real2sim`) uses this
- [render-box-scene-and-task-environment](../skill/render-box-scene-and-task-environment.md) (`skill:render-box-scene-and-task-environment`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this
- [Photoscanned object](../style/splat-and-scanned-reality--photoscanned-object.md) (`style:splat-and-scanned-reality/photoscanned-object`) uses this
- [Articulated objects and furniture](../system/articulated-objects-and-furniture.md) (`system:articulated-objects-and-furniture`) uses this
- [open3d](../tool/open3d.md) (`tool:open3d`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Depth Anything 3 repository](https://github.com/ByteDance-Seed/Depth-Anything-3) · Reviewed 2026-12-14 · real2sim.reconstruct consumes cameras, sparse points, frames and geometry. image.geometry's depth at solved points supplies scale ratios. Check min_pairs, max_scale_spread and max_depth_error.
  **Limit** · The reconstruction worker combines existing measurements. A monocular estimate is not an independent scale reference. A known tag_size_m seen in multiple frames provides a separate anchor.
- [AprilTag authors on the physical side-length convention](https://github.com/AprilRobotics/apriltag) · Reviewed 2026-12-12 · real2sim.reconstruct accepts tag_size_m for a 36h11 AprilTag observed in at least two views. Use the physical distance between detection corners. Supply tag_id when several tags qualify.
  **Limit** · This reference defines the measurement convention. Render Box uses OpenCV detection and its own triangulation. Measuring the printed sheet instead of the detection edge biases the scale.
