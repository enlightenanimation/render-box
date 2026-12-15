# video.camera_solve

Render Box operation · `op:video.camera_solve`

A filmed plate's camera, solved from its own pictures so CG can be laid on it (worker/camera_solve.py): AliceVision 3.3 (MPL-2.0, no learned weights) on CPU, SIFT features matched along the plate and a global structure-from-motion...

- Source: ops.py (OPS['video.camera_solve'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: camera tracking, matchmove, video.camera_solve, 相机解算
- 'matchmove' also names, in rank order: `style:footage-with-vfx/cg-object-in-a-tracked-shot`

## Guidance

A filmed plate's camera, solved from its own pictures so CG can be laid on it (worker/camera_solve.py): AliceVision 3.3 (MPL-2.0, no learned weights) on CPU, SIFT features matched along the plate and a global structure-from-motion solve, then measured. Name one clip as video (start_s, fps when the file has no rate) or the pictures in order as frames (8 to 256, one size; fps default 24); count (default 120, the frames solved) and step (every step-th) choose them; hfov_deg (default 45) is only the lens's first guess: the solve measures the focal. One pinhole lens with a radial k1 for the whole plate, solved. The world: the first solved frame's camera at the origin looking along +Y, up +Z, and the points it sees at a median depth of depth_m (default 5 m; pictures never give the true scale). Writes out/cameras.json (render.camera_solve.v1: the lens at plate size, fx fy cx cy px and k1 on focal-normalised coordinates, and each frame's source frame, time, solved, matrix_world (Blender's camera) and w2c (world to camera, 3x4, x right, y down, z ahead), reprojection RMS and points), out/camera.blend (camera solve_camera keyed every frame from frame 1 at the plate's rate and size, lens on a 36 mm sensor, shift from the principal point, and the mesh solve_points; a pinhole: undistort the plate by k1 first when it is not small), out/points.ply (the points and their colours) and out/metrics.json (studio.report.v1). Blockers: the share of frames solved (min_solved 0.9), the reprojection RMS on the 960 px working frames (max_rms_px 1.5) and the points (min_points 100); warnings: parallax (min_parallax_deg 1; a camera that turns more than it moves) and |k1| (max_abs_k1 0.2; on a camera moving straight ahead the focal and the bend trade off). When fewer than min_solved of the frames are placed the solve runs once more with the next seed (its threads make runs vary) and keeps the better. A failed blocker writes all four files, then fails the call CAMERA_SOLVE_UNRELIABLE naming it: a nodal pan, a blurred whip or a plate with nothing fixed to track is refused, never returned as a camera. Time grows with the frames solved: about 0.27 s a frame on a 3XL (120 frames about 33 s, 25 to 43 s by plate; 48 frames about 11 s); a plate smaller than the 960 px working size is quicker. To finish under 30 s, solve count 100 or fewer, or step 2 over a longer stretch. An image without AliceVision refuses NOT_IN_IMAGE. State: world source. Save only editable source selected for reuse. Merge text by unit or line. Best for a filmed plate's camera for CG. Not for one flat surface: use video.planar_track.

## Choice

- Best for: a filmed plate's camera for CG
- Not for: one flat surface
- Instead: `video.planar_track`
- Costs: cpu on cpu, start 45.0 s, 0.27 s per frame (estimate)
- Limits: a nodal pan, a blurred whip or a plate with nothing fixed to track is refused, never returned as a camera; An image without AliceVision refuses NOT_IN_IMAGE; wall 1800 s
- Evidence (best_for, row): ops.py OPS['video.camera_solve'] guidance
- Evidence (costs, estimate): design estimate from the 12-09 bench on a t2d-standard-16 (16 AMD vCPU), not yet metered live: 120 frames at 960 px solved in 23 to 41 s, median 28 s, over nine
- Evidence (limits, row): ops.py OPS['video.camera_solve'] params and guidance
- Evidence (instead, row): ops.py OPS['video.planar_track'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [alicevision](../tool/alicevision.md) (`tool:alicevision`): ops.py row video.camera_solve: its guidance names alicevision
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row video.camera_solve: its guidance names Blender

## Linked from

- [GeoCalib](../repo/cvg--geocalib.md) (`repo:cvg/geocalib`) uses this
- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-real-to-sim-reconstruction](../skill/render-box-real-to-sim-reconstruction.md) (`skill:render-box-real-to-sim-reconstruction`) uses this
- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`) uses this
- [render-box-real2sim](../skill/render-box-real2sim.md) (`skill:render-box-real2sim`) uses this
- [render-box-screen-or-sign-replacement](../skill/render-box-screen-or-sign-replacement.md) (`skill:render-box-screen-or-sign-replacement`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [CG object in a tracked shot](../style/footage-with-vfx--cg-object-in-a-tracked-shot.md) (`style:footage-with-vfx/cg-object-in-a-tracked-shot`) uses this
- [Oversized CG advert](../style/footage-with-vfx--oversized-cg-advert.md) (`style:footage-with-vfx/oversized-cg-advert`) uses this
- [Set extension](../style/footage-with-vfx--set-extension.md) (`style:footage-with-vfx/set-extension`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this
- [Free-camera fly-through](../style/splat-and-scanned-reality--free-camera-fly-through.md) (`style:splat-and-scanned-reality/free-camera-fly-through`) uses this
- [Point cloud look](../style/splat-and-scanned-reality--point-cloud-look.md) (`style:splat-and-scanned-reality/point-cloud-look`) uses this
- [alicevision](../tool/alicevision.md) (`tool:alicevision`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [AliceVision upstream project](https://github.com/alicevision/AliceVision) · Reviewed 2026-12-12 · For video.camera_solve, align the estimated path to independent control points and retain the solved-frame fraction. The worker sets scene scale using depth_m.
  **Limit** · Low reprojection error on fitted features cannot establish metric scale or correct motion. Include low-parallax shots and moving foregrounds.
