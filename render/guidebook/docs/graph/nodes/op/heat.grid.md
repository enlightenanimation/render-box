# heat.grid

Render Box operation · `op:heat.grid`

Conducts heat on a regular grid of cells: a board and its chip, a heat sink, a wall, a battery pack, a pan (explicit finite volumes in NumPy, on CPU).

- Source: ops.py (OPS['heat.grid'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: heat.grid, 网格热传导求解

## Guidance

Conducts heat on a regular grid of cells: a board and its chip, a heat sink, a wall, a battery pack, a pan (explicit finite volumes in NumPy, on CPU). heat is a render.heat.v1 .json: {"cells": [nx, ny, nz], "cell_m", "T0", "materials": [{"id", "k", "rho", "cp"}] (the first fills the rest), "regions": [{"material", "box"}], "sources": [{"box", "power_W"}], "fixed": [{"box", "T"}], "boundary": {"default" or a side xmin..zmax: {"type": insulated, fixed (T) or convection (h, T_inf)}}, "probes": [{"id", "cell"}]}; a box is [i0, j0, k0, i1, j1, k1], end exclusive; at most 2,000,000 cells. duration runs it at a stable step (dt caps it), samples (50) records it. vary (power, k, h or T0) with target (the source index, the material id, the side or default) and values gives one row each, up to 32: a sweep or the rows a fit compares. Measures a row: T_max, T_min, T_mean, hot_cell, energy_balance_rel, steady_at_s, probe_final, diverged. frames writes out/frames/frame_NNN.png (the slice plane of export_row on one colour scale with its bar and clock) for an explainer or a page. Writes out/rows.npz (probe curves and the field), out/measures.json, out/report.json. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for heat conduction on a regular cell grid. Not for fluid flow: use flow.lbm.

## Choice

- Best for: heat conduction on a regular cell grid
- Not for: fluid flow
- Instead: `flow.lbm`
- Costs: cpu on cpu, start 45.0 s, 10.0 s per call (estimate)
- Limits: at most 2,000,000 cells; vary (power, k, h or T0) with target (the source index, the material id, the side or default) and values gives one row each, up to 32; wall 1800 s
- Evidence (best_for, row): ops.py OPS['heat.grid'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: a 20 x 20 aluminium plate for a minute in two rows with frames in about a second; a run costs about cells x stable steps
- Evidence (limits, row): ops.py OPS['heat.grid'] params and guidance
- Evidence (instead, row): ops.py OPS['flow.lbm'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row heat.grid: writes out/measures.json
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row heat.grid: its guidance names numpy

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-physics-experiment-explainer](../skill/render-box-physics-experiment-explainer.md) (`skill:render-box-physics-experiment-explainer`) uses this
- [Heat transfer and thermal management](../system/heat-transfer-and-thermal-management.md) (`system:heat-transfer-and-thermal-management`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Patankar, Numerical Heat Transfer and Fluid Flow (1980)](https://doi.org/10.1201/9781482234213) · Reviewed 2026-12-14 · heat.grid uses Patankar's control-volume form: harmonic-mean face conductances and a boundary resistance of half a cell plus 1/h; check energy_balance_rel and repeat at half cell_m before trusting a temperature.
  **Limit** · Finite volumes on a regular grid stair-step curved walls and cannot resolve features smaller than a cell; radiation and fluid motion are not modelled, only a convection coefficient at the boundary.
- [Crank and Nicolson, A practical method for numerical evaluation of solutions of partial differential equations of the heat-conduction type (1947)](https://doi.org/10.1017/S0305004100023197) · Reviewed 2026-12-14 · heat.grid takes 0.45 of the explicit stability limit the paper's comparison describes; report dt and steps with the result.
  **Limit** · The explicit step is limited by the smallest cell's diffusion time, so fine cells in a conductive metal make long runs expensive; an implicit scheme is not offered.
