# mesh.volume

Render Box operation · `op:mesh.volume`

Fills a 2D or 3D domain with a finite-element mesh (triangles or tetrahedra), NumPy and SciPy on CPU.

- Source: ops.py (OPS['mesh.volume'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: mesh.volume, 网格体积与质心计算

## Guidance

Fills a 2D or 3D domain with a finite-element mesh (triangles or tetrahedra), NumPy and SciPy on CPU. Give exactly one of domain, a .json {"dim": 2 or 3, "shapes": [...], "subtract": [...], "bounds"?}, whose shapes are {"kind": "box" or "rect", "min", "max"}, {"kind": "sphere" or "circle", "center", "radius"}, {"kind": "cylinder", "p0", "p1", "radius"} (3D), {"kind": "polygon", "points"} (2D) or {"kind": "extrude", "points", "z": [z0, z1]} (3D), joined and with subtract cut away; or surface, a closed .obj or .stl (an open one is refused MESH_NOT_WATERTIGHT). h is the cell size: a regular grid keeps the cells whose centre is inside, splits squares into two triangles and cubes into six tetrahedra, then moves boundary nodes onto the true boundary (snap, default on; shapes keep sharp edges, a surface's edges round by up to h). Writes out/mesh.npz (points, cells, facets: fem.solve's input), out/mesh.vtu (ParaView, meshio), out/quality.json and out/metrics.json: blockers finite and inverted (no element folded); warnings measure (area or volume within tolerance, default 0.03, of the reference: the shapes sampled four times finer, or the surface's enclosed volume) and quality_min (worst element at least 0.1 of a regular one). State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for finite-element meshes of a domain. Not for solving on the mesh: use fem.solve.

## Choice

- Best for: finite-element meshes of a domain
- Not for: solving on the mesh
- Instead: `fem.solve`
- Costs: cpu on cpu, start 45.0 s, 5.0 s per call (estimate)
- Limits: stl (an open one is refused MESH_NOT_WATERTIGHT); shapes keep sharp edges, a surface's edges round by up to h); wall 1800 s
- Evidence (best_for, row): ops.py OPS['mesh.volume'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: a sphere at h = radius / 7 (1,700 nodes, 7,400 tetrahedra) in under a second; the cost grows with the cell count, (size / 
- Evidence (limits, row): ops.py OPS['mesh.volume'] params and guidance
- Evidence (instead, row): ops.py OPS['fem.solve'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row mesh.volume: writes out/quality.json
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row mesh.volume: its guidance names numpy
- uses [scipy](../tool/scipy.md) (`tool:scipy`): ops.py row mesh.volume: its guidance names scipy

## Linked from

- [render-box-geometry-clean-up-meshing-and-case-setup](../skill/render-box-geometry-clean-up-meshing-and-case-setup.md) (`skill:render-box-geometry-clean-up-meshing-and-case-setup`) uses this
- [render-box-solver-or-simulator-written-from-scratch](../skill/render-box-solver-or-simulator-written-from-scratch.md) (`skill:render-box-solver-or-simulator-written-from-scratch`) uses this
- [Smoke, gas and aerodynamics](../system/smoke-gas-and-aerodynamics.md) (`system:smoke-gas-and-aerodynamics`) uses this
- [Soft bodies, elastic solids and soft robots](../system/soft-bodies-elastic-solids-and-soft-robots.md) (`system:soft-bodies-elastic-solids-and-soft-robots`) uses this
- [Structures under load](../system/structures-under-load.md) (`system:structures-under-load`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Kuhn, Some combinatorial lemmas in topology (1960): the six-simplex subdivision of a cube](https://doi.org/10.1147/rd.45.0518) · Reviewed 2026-12-14 · mesh.volume splits every kept grid cube into the six Kuhn tetrahedra along its main diagonal; the split matches across neighbouring cubes, so the mesh is conforming without a Delaunay step.
  **Limit** · A grid mesh is graded nowhere: cells are the same size everywhere, so a thin wall or a small hole needs a small h for the whole domain. Sharp edges of a surface input come out rounded by up to about h.
- [Ericson, Real-Time Collision Detection (2004), section 5.1.5: closest point on a triangle to a point](https://realtimecollisiondetection.net/) · Reviewed 2026-12-14 · mesh.volume moves the boundary nodes of a mesh made from a closed .obj or .stl surface onto that surface with this routine.
  **Limit** · The closest-point routine finds the nearest point on each candidate triangle; the worker checks the 16 triangles whose centres are nearest, which can miss the true nearest triangle of a coarse surface with long thin faces.
