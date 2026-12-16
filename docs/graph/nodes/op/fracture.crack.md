# fracture.crack

Render Box operation · `op:fracture.crack`

Cracks a plate where the physics says, not where a cut was drawn: a bond-based peridynamic solid in plane stress (NumPy on CPU) whose bonds break past the critical stretch set by the toughness G_c (J/m^2), so a crack starts, runs,...

- Source: ops.py (OPS['fracture.crack'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: fracture.crack, 近场动力学裂纹扩展

## Guidance

Cracks a plate where the physics says, not where a cut was drawn: a bond-based peridynamic solid in plane stress (NumPy on CPU) whose bonds break past the critical stretch set by the toughness G_c (J/m^2), so a crack starts, runs, branches, turns round a hole or stops by itself. size [w, h] m, dx the point spacing, E (Pa), density, thickness; notches x0, y0, x1, y1 a notch, flat, and holes x, y, r a hole, flat; load pull or shear (the top and bottom grip move at speed m/s) or impact (points within radius of at start at speed along direction); duration s, frames. G_c_values sweeps up to 32 toughness values (the strength parameter a robustness study needs); target_crack_length_m or target_break_time_s with G_c_bounds fits the toughness to an observed crack by bisection. Writes out/crack.npz (damage and positions a frame), out/crack.json (per solve the crack length, first break, path, pieces, peak grip force and, for a notched pull, the Griffith stress beside the measured one), out/frames/*.png and out/report.json. Film-grade and study-grade 2D; a 3D shatter uses mesh.fracture. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for physically run cracks in a plate. Not for pre-cut Voronoi destruction pieces: use mesh.fracture.

## Choice

- Best for: physically run cracks in a plate
- Not for: pre-cut Voronoi destruction pieces
- Instead: `mesh.fracture`
- Costs: cpu on cpu, start 45.0 s, 30.0 s per call (estimate)
- Limits: G_c_values sweeps up to 32 toughness values (the strength parameter a robustness study needs); wall 1800 s
- Evidence (best_for, row): ops.py OPS['fracture.crack'] guidance
- Evidence (costs, estimate): estimate: a 2,500-point plate over 600 steps in about 3 s on one core; time grows with points times steps, and each G_c value or fit step is one more solve
- Evidence (limits, row): ops.py OPS['fracture.crack'] params and guidance
- Evidence (instead, row): ops.py OPS['mesh.fracture'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row fracture.crack: writes out/crack.json
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row fracture.crack: its guidance names numpy

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Silling, Reformulation of elasticity theory for discontinuities and long-range forces (2000)](https://www.sciencedirect.com/science/article/pii/S0022509699000290) · Reviewed 2026-12-14 · fracture.crack's bonds, their micromodulus and their breaking by critical stretch follow this model.
  **Limit** · Bond-based peridynamics fixes Poisson's ratio at 1/3 in plane stress; a material far from it needs a state-based model.
- [Ha and Bobaru, Studies of dynamic crack propagation and crack branching with peridynamics (2010)](https://doi.org/10.1007/s10704-010-9442-4) · Reviewed 2026-12-14 · The 2D micromodulus c = 9E / (pi t delta^3) and critical stretch s0 = sqrt(4 pi G_c / (9 E delta)) fracture.crack uses.
  **Limit** · The 2D constants assume plane stress and a uniform lattice; the surface points near an edge are softer than the bulk.
