# points.grid

Render Box operation · `op:points.grid`

Turns a captured point cloud into simulation terrain or obstacles.

- Source: ops.py (OPS['points.grid'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: heightfield, occupancy grid, points.grid, terrain from point cloud, 占据栅格, 高度场

## Guidance

Turns a captured point cloud into simulation terrain or obstacles. points is a .ply (ascii or binary, x y z read, other properties skipped: real2sim.reconstruct's out/points.ply, splat.train's out/splats.ply) or an .npz with an array named points; bounds [x0, y0, z0, x1, y1, z1] crops it first; metres, z up. mode heightfield (default) bins into cell_m (0.05) squares, takes the percentile height a cell (100: the top; lower it to ignore thin overhangs), keeps cells with min_points (1) and fills holes from their neighbours; writes out/hfield.bin (MuJoCo's binary heightfield), out/hfield.png (a grey preview) and out/hfield.xml (the asset and the geom at the cloud's place, to paste into physics.compose's scene). With reference_z (a level floor's height) it measures reference_rms_m, which must be at most tolerance_m (0.02). mode occupancy marks voxels of cell_m holding min_points and merges each run along x into a box: out/boxes.xml (MJCF box geoms) and the grid in out/rows.npz. Measures: points, rows, cols, filled_share, holes_left, base_z, height_range_m (heightfield) or voxels, boxes, dropped_points (occupancy); verdict pass needs finite and no hole left (heightfield) or one voxel occupied. Writes out/measures.json and out/report.json too. Repeats to the bit. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for point clouds into terrain or obstacles. Not for fused meshes from depth: use mesh.from_depth.

## Choice

- Best for: point clouds into terrain or obstacles
- Not for: fused meshes from depth
- Instead: `mesh.from_depth`
- Costs: cpu on cpu, start 45.0 s, 1.0 s per call (estimate)
- Limits: With reference_z (a level floor's height) it measures reference_rms_m, which must be at most tolerance_m (0; wall 600 s
- Evidence (best_for, row): ops.py OPS['points.grid'] guidance
- Evidence (costs, estimate): design estimate: one sort of the points and a few passes over the grid
- Evidence (limits, row): ops.py OPS['points.grid'] params and guidance
- Evidence (instead, row): ops.py OPS['mesh.from_depth'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row points.grid: writes out/measures.json
- uses [boxes](../tool/boxes.md) (`tool:boxes`): ops.py row points.grid: its guidance names boxes
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row points.grid: its guidance names mujoco

## Linked from

- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo XML reference: hfield](https://mujoco.readthedocs.io/en/stable/XMLreference.html#asset-hfield) · Reviewed 2026-12-14 · points.grid writes the binary heightfield file (rows, columns, then normalised float heights) and the size attribute (half extents, height and base) that MuJoCo's hfield asset reads.
  **Limit** · Each cell keeps one height, so overhangs, stair nosings under a cell and thin poles are lost; choose cell_m below the smallest step that matters.
- [High resolution maps from wide angle sonar](https://doi.org/10.1109/ROBOT.1985.1087316) · Reviewed 2026-12-14 · points.grid's occupancy mode marks a regular voxel grid from sensed points, the occupancy-grid representation this paper introduced.
  **Limit** · A point count threshold is not a probabilistic occupancy estimate; free space is not marked.
