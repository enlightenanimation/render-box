# real2sim.fit_pose

Render Box operation · `op:real2sim.fit_pose`

Snaps one object's model onto its reference points: the move (and, asked, the scale) that lays it on what was filmed.

- Source: ops.py (OPS['real2sim.fit_pose'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: align object pose, pose fitting, real2sim.fit_pose, 姿态拟合

## Guidance

Snaps one object's model onto its reference points: the move (and, asked, the scale) that lays it on what was filmed. mesh is the object as it sits in the scene now, in world coordinates (.ply, .obj, .stl, .off, .glb or .gltf; a point cloud works too); reference its reference/objects/<name>.ply from real2sim.reconstruct. dof: rigid (turn and move, the default), rigid_scale (and one scale, within max_scale 1.5) or floor (move along x and y and turn about z: an object resting on the floor). Open3D's point-to-plane ICP with a robust loss from a few seeds (the identity, and quarter turns about z within max_rotation_deg: 180 for floor, else 45), then SciPy's bounded soft-L1 least squares over those degrees, max_shift_m (0.5) from where it starts (adapted from AHa-3D's pose solver, Apache-2.0). Writes out/pose.json (render.real2sim.pose.v1: transform, a 4x4 to multiply onto the object's matrix_world, its translation, Blender XYZ Euler angles and scale, before and after), out/report.json and out/metrics.json: blockers points (min_points 200), fitness (the share of reference points within tolerance_m 0.02 m of the model, min_fitness 0.6) and rms_m; warnings improved, ambiguous (another turn at least 30 degrees away fits almost as well: a symmetric object, check its front) and bound (a bound stopped the fit). State: world source. Kept in a world, its outputs are source that people and agents go on editing; a merge merges them by unit or by line.

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row real2sim.fit_pose: its guidance names Blender
- uses [open3d](../tool/open3d.md) (`tool:open3d`): ops.py row real2sim.fit_pose: its guidance names open3d
- uses [scipy](../tool/scipy.md) (`tool:scipy`): ops.py row real2sim.fit_pose: its guidance names scipy

## Linked from

- [render-box-real2sim](../skill/render-box-real2sim.md) (`skill:render-box-real2sim`) uses this
- [open3d](../tool/open3d.md) (`tool:open3d`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Open3D ICP registration guide](https://www.open3d.org/docs/release/tutorial/pipelines/icp_registration.html) · Reviewed 2026-12-12 · real2sim.fit_pose initializes with point-to-plane ICP, then applies bounded refinement. An external point-to-point baseline can use the same initial transforms and observations.
  **Limit** · The operation has no ICP variant switch. Symmetry and weak overlap can cause false alignment. Score withheld landmarks in physical units and retain failed fits.
- [AHa-3D author implementation of pose refinement](https://github.com/KevinXu02/aha-3d) · Reviewed 2026-12-12 · real2sim.fit_pose combines a point-to-plane ICP initialization with bounded least squares on the chosen dof. Check max_shift_m, max_rotation_deg, max_scale and min_fitness.
  **Limit** · The worker reimplements the approach. A low residual can correspond to the wrong symmetric orientation or an incomplete surface.
