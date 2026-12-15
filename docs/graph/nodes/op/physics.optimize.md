# physics.optimize

Render Box operation · `op:physics.optimize`

Which parameters matter, and the best design within bounds: samples a MuJoCo model's parameters on a Sobol sequence, measures each one's sensitivity index and searches for the best values, on CPU.

- Source: ops.py (OPS['physics.optimize'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: design optimisation, parameter sweep, physics.optimize, sensitivity analysis, 参数优化
- 'design optimisation' also names, in rank order: `skill:render-box-parameter-sweep-robustness-and-design-optimisation`
- 'parameter sweep' also names, in rank order: `skill:render-box-parameter-sweep-robustness-and-design-optimisation`

## Guidance

Which parameters matter, and the best design within bounds: samples a MuJoCo model's parameters on a Sobol sequence, measures each one's sensitivity index and searches for the best values, on CPU. model is the MJCF .xml; design is a .json {"params": [{"name", "lo", "hi"}], "steps", "objective": {"quantity", "reduce", "goal", "target"}}: at most 8 params, named as physics.fit names them (body_mass:<body>, geom_friction:<geom>, joint_damping:<joint>, joint_stiffness:<joint>, joint_armature:<joint>, joint_frictionloss:<joint>, gravity_z, qvel0:<joint>); quantity is qpos:<joint>, qvel:<joint>, body_pos:<body>:<x|y|z> or site_pos:<site>:<x|y|z>, read over one run of steps from keyframe 0 with its controls held; reduce is final, max, min, mean or abs_max; goal is min, max or target (with target, a number). samples (64; a power of two, 8 to 1,024) rows of an unscrambled Sobol sequence fill two matrices; sensitivity (on) runs the mixed matrices too and reports each parameter's first-order and total index (Jansen's estimators), with the same indices from half the rows; then a bounded Nelder-Mead search from the best sample spends what max_evals leaves (default: the sample's runs plus 200; the sample costs samples times (2 + params) runs, or times 2 without sensitivity). Writes out/optimum.json (each value, the quantity, the indices), out/samples.json (every run's values, quantity and cost: the sweep's table), out/model_best.xml (run it with physics.run; a qvel0 value is a start state and stays in optimum.json), out/rows.npz (the best run, physics.run's form), out/report.json and out/metrics.json: blockers finite and rerun (a model compiled afresh from the file repeats the optimum outside the optimiser); warnings on_bound (a value sits on a bound: widen it), dt_half (the quantity at half the timestep within tolerance, default 0.02 relative) and indices_stable (the indices move at most 0.1 when the sample doubles). Serial, so the same call repeats to the bit. State: world source. Save only editable source selected for reuse. Merge text by unit or line. Best for parameter sensitivity and best design in bounds. Not for matching one target motion: use physics.fit.

## Choice

- Best for: parameter sensitivity and best design in bounds
- Not for: matching one target motion
- Instead: `physics.fit`
- Costs: cpu on cpu, start 45.0 s, 60.0 s per call (estimate)
- Limits: at most 8 params, named as physics; 02 relative) and indices_stable (the indices move at most 0; wall 3600 s
- Evidence (best_for, row): ops.py OPS['physics.optimize'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: 64 samples of two parameters with sensitivity and the search, 320 runs of 800 steps, in under two seconds; a run costs one
- Evidence (limits, row): ops.py OPS['physics.optimize'] params and guidance
- Evidence (instead, row): ops.py OPS['physics.fit'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row physics.optimize: writes out/optimum.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row physics.optimize: its guidance names mujoco

## Linked from

- [render-box-parameter-sweep-and-design-optimisation](../skill/render-box-parameter-sweep-and-design-optimisation.md) (`skill:render-box-parameter-sweep-and-design-optimisation`) uses this
- [render-box-parameter-sweep-robustness-and-design-optimisation](../skill/render-box-parameter-sweep-robustness-and-design-optimisation.md) (`skill:render-box-parameter-sweep-robustness-and-design-optimisation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Joe and Kuo, Sobol sequence direction numbers (new-joe-kuo-6)](https://web.maths.unsw.edu.au/~fkuo/sobol/) · Reviewed 2026-12-14 · physics.optimize builds its sample from these direction numbers in Gray-code order. samples must be a power of two so each parameter's range is covered evenly.
  **Limit** · The sequence is unscrambled, so it carries no error estimate of its own. The worker reports the indices again from half the rows instead.
- [Saltelli et al., Variance based sensitivity analysis of model output (2010)](https://doi.org/10.1016/j.cpc.2009.09.018) · Reviewed 2026-12-14 · physics.optimize uses the A, B and mixed matrices and Jansen's estimators for each parameter's first-order and total index when sensitivity is on.
  **Limit** · Indices describe variance of the reduced quantity inside the stated bounds only. Small samples can give slightly negative values.
- [Nelder and Mead, A simplex method for function minimization (1965)](https://doi.org/10.1093/comjnl/7.4.308) · Reviewed 2026-12-14 · physics.optimize spends the runs max_evals leaves after the sample on a bounded simplex search of the objective in design.
  **Limit** · A simplex search finds a local optimum. The worker starts it from the best sampled point and warns when a value ends on a bound.
