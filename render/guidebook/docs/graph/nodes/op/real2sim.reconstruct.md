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

A filmed room as a metric reference world (World v0), on CPU in a few seconds: it joins what other ops measured. Run video.camera_solve on the plate, image.geometry (MoGe-2, metric depth) on the chosen pictures (2 to 32 solved frames, spread along the plate; give it fov_x_deg from the solve's lens, 2 atan(width / 2 fx)), and image.segment or video.segment for each object's masks, then name them here: cameras and points are camera_solve's out/cameras.json and out/points.ply; frames the pictures, geometry each one's out/geometry.npz and indices each one's frame index in the solve, three lists in the same order; objects (optional) a .json {"objects": [{"name", "masks": {picture: mask.png}}]} (at most 8). The scale: each picture's ratio is the median of MoGe's depth over the solve's at the solve's own points it sees (at least min_pairs, 20), and the world's scale is the ratios' median; every depth is then aligned to it. MoGe's metric scale is a learned guess: on two TUM office plates with motion-capture cameras the world's scale came out 14 and 10 per cent off from three pictures, 11 per cent from eight (10 Dec 2026). To fix the metres, put an AprilTag (36h11, printed at a size you measure) in the room and give its side, the black square's outer edge, as tag_size_m (and tag_id when more than one tag shows): its corners, found in every picture and triangulated from the solve's cameras, set the scale (a 0.5 m tag about 25 to 30 px wide in three 160x120 pictures: 0.6 per cent off on a local run, 10 Dec 2026, and 1.8 per cent on the hosted engine with MoGe's depth 15 per cent high, where depth alone was 15 per cent off, 12 Dec 2026; a larger tag in the picture does better), and MoGe's own reading stays beside it as depth_scale; fewer than two pictures showing it fails REAL2SIM_UNRELIABLE. Without a tag, check a size you know (a door, a table) before trusting the metres. A solve with a wrong focal shows as disagreeing pictures: 0.27 spread on a TUM plate solved at 47.6 degrees for its true 61.7. Writes out/world/ for world_create: world.json (render.real2sim.world.v1: scale, each frame's picture, aligned depth, masks, lens at its size and OpenCV w2c in metres), cameras.json (the solve made metric), frames/, depth/NNNN.npz (depth, float32 m, 0 where none), masks/<object>/, reference/points.ply (every picture's depth back-projected, a voxel_m grid, 0.01 m, outliers left out) and reference/objects/<object>.ply; out/report.json; out/metrics.json (studio.report.v1). Blockers: scale_spread (the farthest picture's ratio from the scale, over the scale, max_scale_spread 0.15), frames_scaled (at least 2) and depth_error (the aligned depth's median relative error at the solve's points, max_depth_error 0.1); warning: the lens's k1 above 0.05 (undistort the plate first). A failed blocker writes everything, then fails REAL2SIM_UNRELIABLE naming it, as does a solve no picture's depth can scale (fewer than min_pairs shared points); a picture that is not a solved frame, or a depth or mask of another size, fails the call with the reason. Next: build the scene in a Blender session, render it with passes: true from these cameras, and measure it with measure.xray. State: world source. Kept in a world, its outputs are source that people and agents go on editing; a merge merges them by unit or by line.

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row real2sim.reconstruct: its guidance names Blender
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): ops.py row real2sim.reconstruct: its guidance names OpenCV

## Linked from

- [render-box-real2sim](../skill/render-box-real2sim.md) (`skill:render-box-real2sim`) uses this
- [open3d](../tool/open3d.md) (`tool:open3d`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MoGe upstream repository and MoGe-2 metric geometry outputs](https://github.com/microsoft/MoGe) · Reviewed 2026-12-12 · real2sim.reconstruct consumes cameras, sparse points, frames and geometry. Metric depth at solved points supplies scale ratios. Check min_pairs, max_scale_spread and max_depth_error.
  **Limit** · The reconstruction worker combines existing measurements. A monocular estimate is not an independent scale reference. A known tag_size_m seen in multiple frames provides a separate anchor.
- [AprilTag authors on the physical side-length convention](https://github.com/AprilRobotics/apriltag) · Reviewed 2026-12-12 · real2sim.reconstruct accepts tag_size_m for a 36h11 AprilTag observed in at least two views. Use the physical distance between detection corners. Supply tag_id when several tags qualify.
  **Limit** · This reference defines the measurement convention. Render Box uses OpenCV detection and its own triangulation. Measuring the printed sheet instead of the detection edge biases the scale.
