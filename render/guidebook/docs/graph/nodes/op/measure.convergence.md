# measure.convergence

Render Box operation · `op:measure.convergence`

Measures a hand-written solver's observed order of accuracy and what it should conserve, as a run record (out/metrics.json, studio.report.v1).

- Source: ops.py (OPS['measure.convergence'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: convergence study, measure.convergence, order of accuracy, 收敛阶

## Guidance

Measures a hand-written solver's observed order of accuracy and what it should conserve, as a run record (out/metrics.json, studio.report.v1). errors is the .json the solver's own check writes: {"scheme_order": p, "levels": [{"h", "error"}, ...], "conserved": {"name", "values": [...]}}: levels are three or more resolutions of one case (h the step or cell size, error a norm against the closed form), conserved an optional logged quantity (energy, mass, momentum). The observed order is the least-squares slope of log error on log h; each neighbouring pair's order rides beside it. Blockers: levels (three distinct), decreasing (error falls with h), order (within tolerance, default 0.3, of scheme_order) and, with conserved, drift (largest relative departure from the first value at most drift_tolerance, default 0.001); warning: asymptotic (the finest pair's order within tolerance). It reads numbers only: the solver runs in sandbox.run. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a solver's observed order of accuracy. Not for trajectories: use measure.trajectory.

## Choice

- Best for: a solver's observed order of accuracy
- Not for: trajectories
- Instead: `measure.trajectory`
- Costs: cpu on cpu, start 45.0 s, 1.0 s per call (estimate)
- Limits: 3, of scheme_order) and, with conserved, drift (largest relative departure from the first value at most drift_tolerance, default 0; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['measure.convergence'] guidance
- Evidence (costs, estimate): design estimate: arithmetic over at most 64 levels and one logged series
- Evidence (limits, row): ops.py OPS['measure.convergence'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.trajectory'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.convergence: writes out/metrics.json

## Linked from

- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-geometry-clean-up-meshing-and-case-setup](../skill/render-box-geometry-clean-up-meshing-and-case-setup.md) (`skill:render-box-geometry-clean-up-meshing-and-case-setup`) uses this
- [render-box-solver-or-simulator-written-from-scratch](../skill/render-box-solver-or-simulator-written-from-scratch.md) (`skill:render-box-solver-or-simulator-written-from-scratch`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Roy, Review of code and solution verification procedures for computational simulation (2005)](https://doi.org/10.1016/j.jcp.2004.10.036) · Reviewed 2026-12-14 · measure.convergence fits the observed order from the levels in errors and compares it with scheme_order within tolerance; drift_tolerance bounds the conserved quantity.
  **Limit** · An observed order is meaningful only inside the asymptotic range and when the errors are against an exact solution of the same equations.
