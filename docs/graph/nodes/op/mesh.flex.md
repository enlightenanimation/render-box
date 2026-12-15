# mesh.flex

Render Box operation · `op:mesh.flex`

Turns mesh.volume's mesh.npz into a MuJoCo deformable body: out/flex.xml holds a flexcomp of type direct (3D tetrahedra as a soft solid, or a 2D mesh as a sheet of thickness in the z = 0 plane) at pos, with linear elasticity (young in...

- Source: ops.py (OPS['mesh.flex'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: mesh.flex, 柔性网格弯曲模拟

## Guidance

Turns mesh.volume's mesh.npz into a MuJoCo deformable body: out/flex.xml holds a flexcomp of type direct (3D tetrahedra as a soft solid, or a 2D mesh as a sheet of thickness in the z = 0 plane) at pos, with linear elasticity (young in pascals, poisson, damping), mass from density times the mesh's volume (or area times thickness), contact radius (default a tenth of the mean edge), pin (a box of nodes held fixed: min then max, [x0, y0, x1, y1] in 2D or six numbers in 3D) and a floor unless floor is false. Copy its flexcomp into a physics.compose or mesh.collision_set scene beside rigid task objects and run it with physics.run. out/metrics.json: blockers finite, inverted (no element of zero or negative volume), mass and, where MuJoCo is in the image, compiled (MuJoCo loads the model); pinned warns when a pin box holds no node. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for a volume mesh as a MuJoCo soft body. Not for static field solves: use fem.solve.

## Choice

- Best for: a volume mesh as a MuJoCo soft body
- Not for: static field solves
- Instead: `fem.solve`
- Costs: cpu on cpu, start 45.0 s, 2.0 s per call (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['mesh.flex'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: a 225-node block in well under a second
- Evidence (limits, row): ops.py OPS['mesh.flex'] params and guidance
- Evidence (instead, row): ops.py OPS['fem.solve'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row mesh.flex: writes out/metrics.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row mesh.flex: its guidance names mujoco
- uses [pin](../tool/pin.md) (`tool:pin`): ops.py row mesh.flex: its guidance names pin

## Linked from

- [render-box-geometry-clean-up-meshing-and-case-setup](../skill/render-box-geometry-clean-up-meshing-and-case-setup.md) (`skill:render-box-geometry-clean-up-meshing-and-case-setup`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo XML reference: flexcomp](https://mujoco.readthedocs.io/en/stable/XMLreference.html) · Reviewed 2026-12-14 · mesh.flex writes a flexcomp of type direct with point and element lists, an elasticity child and pins.
  **Limit** · MuJoCo's flex elasticity is linear and its contact uses spheres of the given radius at the vertices.
