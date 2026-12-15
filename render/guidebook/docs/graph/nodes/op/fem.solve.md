# fem.solve

Render Box operation · `op:fem.solve`

Solves a linear field problem on mesh.volume's mesh with linear finite elements (NumPy and SciPy on CPU).

- Source: ops.py (OPS['fem.solve'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: fem.solve, 有限元结构求解

## Guidance

Solves a linear field problem on mesh.volume's mesh with linear finite elements (NumPy and SciPy on CPU). mesh is its mesh.npz; problem is a .json with kind: poisson or heat (material {conductivity, density, specific_heat}, source, dirichlet, neumann [{where, flux}], convection [{where, h, ambient}], coolant [{where, inlet, mass_flow, cp, h, axis, direction, segments}]: steady conjugate heat transfer, a stream whose bulk temperature rises along axis as it takes heat from the wetted wall, solved with the solid as one system (outlet, heat taken and the bulk profile in metrics), transient {dt, steps, initial} for backward-Euler time steps), elasticity (material {young, poisson, density}, plane: strain or stress in 2D, gravity [..], traction [{where, traction: [..]}], dirichlet [{where, fix: [axes], value}], springs [{where, stiffness}]: an elastic support per area; material model neo_hookean solves large deformation of a compressible neo-Hookean solid by Newton's method, plane strain in 2D, over load_steps: a count n or a list of load factors in order (ramp, hold, unload: a boundary schedule) scaling tractions, gravity and fixed values together, with load_history of displacement and reactions per factor; an inverting element is refused UNSTABLE; material model viscoelastic {young (instantaneous), poisson, prony [{weight, tau}]} with dt steps a generalised Maxwell solid through time, each load step dt seconds: a held load creeps to the long-term modulus, an unload recovers, load_history per time), modes (the lowest count eigenpairs, field elastic or scalar, wave_speed for a scalar field's frequencies) or helmholtz (wavenumber, source, absorbing [{where}]). regions [{box or sphere, conductivity, young, poisson, density}] give the cells whose centre is inside their own material values. A where is "all", a plane {"x": value} (every node of the facet on it), {"box": [[min], [max]]} or {"sphere": {center, radius}} (the facet's centre inside), with optional tol. Values and sources are numbers or formulas in x, y, z, t (sin, cos, exp, sqrt, pi...). Writes out/solution.npz, out/solution.vtu (with von Mises stress per element for elasticity), out/field.png (a colour map with a scalar bar: 2D exactly, 3D on the middle z plane), out/probes.json (values at problem.probes) and out/metrics.json: blockers finite, residual (at most tolerance, default 1e-8) and, for static heat, Poisson and elasticity, balance (supports and convection carry exactly what the loads put in); helmholtz warns below ten points a wavelength. Check mesh independence by solving at h, h/2 and h/4 and handing the probe errors to measure.convergence. plate (2D mesh of a flat mid-surface: thickness, material {young, poisson}, load as a pressure, supports [{where, type clamped or simple}] covering every edge) bends a thin Kirchhoff plate in the Ciarlet-Raviart mixed form; free edges are refused UNSUPPORTED. A membrane under tension is poisson with conductivity the tension. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for linear field problems on a volume mesh. Not for meshing a domain: use mesh.volume.

## Choice

- Best for: linear field problems on a volume mesh
- Not for: meshing a domain
- Instead: `mesh.volume`
- Costs: cpu on cpu, start 45.0 s, 10.0 s per call (estimate)
- Limits: an inverting element is refused UNSTABLE; blockers finite, residual (at most tolerance, default 1e-8) and, for static heat, Poisson and elasticity, balance (supports and convection c; free edges are refused UNSUPPORTED; wall 3600 s
- Evidence (best_for, row): ops.py OPS['fem.solve'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: a 3D bar of 2,000 nodes in tension and a 2D membrane's modes in under a second each; a direct solve grows faster than the 
- Evidence (limits, row): ops.py OPS['fem.solve'] params and guidance
- Evidence (instead, row): ops.py OPS['mesh.volume'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row fem.solve: writes out/probes.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row fem.solve: writes out/field.png
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row fem.solve: its guidance names numpy
- uses [scipy](../tool/scipy.md) (`tool:scipy`): ops.py row fem.solve: its guidance names scipy

## Linked from

- [render-box-geometry-clean-up-meshing-and-case-setup](../skill/render-box-geometry-clean-up-meshing-and-case-setup.md) (`skill:render-box-geometry-clean-up-meshing-and-case-setup`) uses this
- [render-box-solver-or-simulator-written-from-scratch](../skill/render-box-solver-or-simulator-written-from-scratch.md) (`skill:render-box-solver-or-simulator-written-from-scratch`) uses this
- [Cloth, rope and thin shells](../system/cloth-rope-and-thin-shells.md) (`system:cloth-rope-and-thin-shells`) uses this
- [Fracture and destruction](../system/fracture-and-destruction.md) (`system:fracture-and-destruction`) uses this
- [Heat transfer and thermal management](../system/heat-transfer-and-thermal-management.md) (`system:heat-transfer-and-thermal-management`) uses this
- [Soft bodies, elastic solids and soft robots](../system/soft-bodies-elastic-solids-and-soft-robots.md) (`system:soft-bodies-elastic-solids-and-soft-robots`) uses this
- [Structures under load](../system/structures-under-load.md) (`system:structures-under-load`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Hughes, The Finite Element Method: Linear Static and Dynamic Finite Element Analysis (2000)](https://store.doverpublications.com/products/9780486411811) · Reviewed 2026-12-14 · fem.solve assembles P1 stiffness, mass and boundary matrices for the heat, Poisson, elasticity, modal and Helmholtz problems and solves them with SciPy's sparse direct solver (conjugate gradients above 80,000 unknowns).
  **Limit** · Linear (P1) elements are stiff in bending and nearly incompressible materials (Poisson ratio near 0.5): refine the mesh and check convergence with measure.convergence before trusting a deflection or a stress peak. Stress is constant in each element.
- [SciPy sparse eigensolver eigsh (ARPACK, shift-invert mode)](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.linalg.eigsh.html) · Reviewed 2026-12-14 · fem.solve's modes problem finds the lowest count eigenpairs of K x = lambda M x with eigsh and a small negative shift.
  **Limit** · Shift-invert finds the eigenvalues nearest the shift; with no supports the six rigid modes come first at about zero.
- [Ciarlet and Raviart 1974, A mixed finite element method for the biharmonic equation](https://doi.org/10.1016/B978-0-12-208350-1.50008-X) · Reviewed 2026-12-14 · fem.solve's plate problem solves Kirchhoff bending as two coupled second-order problems with linear elements.
  **Limit** · Free edges cannot be held in this form and are refused; moments converge more slowly than deflection.
