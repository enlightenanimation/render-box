# mesh.from_depth

Render Box operation · `op:mesh.from_depth`

Fuses depth pictures with known cameras into one closed triangle mesh.

- Source: ops.py (OPS['mesh.from_depth'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: mesh.from_depth, 深度图重建封闭网格

## Guidance

Fuses depth pictures with known cameras into one closed triangle mesh. views is a .json: intrinsics {fx, fy, cx, cy} (or one a view), views [{depth: a .npy in metres or a 16-bit .png times depth_scale, default 0.001; pose: 4 by 4 camera to world, OpenCV axes}], bounds [[min], [max]] in metres, voxel (cell size; at most 8,000,000 voxels), optional truncation (default 3 voxels) and zero (far: depth 0 sees nothing along that ray; unknown: no reading). Each picture is fused into a truncated signed distance (Curless and Levoy), and marching tetrahedra on Kuhn's six tetrahedra a cube draws its zero level inside a border of free space, so the surface is closed: out/mesh.obj (metres, faces out) for mesh.collision, mesh.collision_set or mesh.volume's surface, out/tsdf.npz and out/metrics.json: blockers finite, watertight (every edge on two triangles) and oriented (positive volume); warnings observed (the share of near-surface voxels some view saw, at least observed_min, default 0.5) and bodies (one closed piece). Poses come from video.camera_solve, depth from image.geometry or a depth camera. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for fusing depth pictures into one mesh. Not for splats from pictures: use splat.train.

## Choice

- Best for: fusing depth pictures into one mesh
- Not for: splats from pictures
- Instead: `splat.train`
- Costs: cpu on cpu, start 45.0 s, 10.0 s per call (estimate)
- Limits: at most 8,000,000 voxels), optional truncation (default 3 voxels) and zero (far; wall 1800 s
- Evidence (best_for, row): ops.py OPS['mesh.from_depth'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: ten 64 x 64 depth pictures into 64,000 voxels in about a second; the cost is voxels times views
- Evidence (limits, row): ops.py OPS['mesh.from_depth'] params and guidance
- Evidence (instead, row): ops.py OPS['splat.train'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row mesh.from_depth: writes out/metrics.json
- uses [Wavefront OBJ](../format/obj.md) (`format:obj`): ops.py row mesh.from_depth: writes out/mesh.obj
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): ops.py row mesh.from_depth: its guidance names OpenCV

## Linked from

- [render-box-geometry-clean-up-meshing-and-case-setup](../skill/render-box-geometry-clean-up-meshing-and-case-setup.md) (`skill:render-box-geometry-clean-up-meshing-and-case-setup`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Curless and Levoy 1996, A volumetric method for building complex models from range images](https://doi.org/10.1145/237170.237269) · Reviewed 2026-12-14 · mesh.from_depth fuses each depth picture into a truncated signed distance averaged over views, as in this paper.
  **Limit** · Equal weights a view and no surface normal weighting; thin parts below two voxels vanish.
- [Doi and Koide 1991, An efficient method of triangulating equi-valued surfaces by using tetrahedral cells](https://doi.org/10.1093/ietisy/e74-d.1.214) · Reviewed 2026-12-14 · Marching tetrahedra on a conforming split of each cube gives a closed manifold surface without marching cubes' ambiguous cases.
  **Limit** · More triangles than marching cubes at the same voxel size; smooth or decimate before heavy use.
