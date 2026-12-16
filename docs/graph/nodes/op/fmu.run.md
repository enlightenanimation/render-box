# fmu.run

Render Box operation · `op:fmu.run`

Simulates a Functional Mock-up Unit (.fmu, FMI 2 or 3, co-simulation or model exchange) with FMPy (BSD-2-Clause): a plant model exported from Modelica, Simulink or another tool, for a digital twin or beside a physics.run.

- Source: ops.py (OPS['fmu.run'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: fmu.run, 运行功能模型单元仿真

## Guidance

Simulates a Functional Mock-up Unit (.fmu, FMI 2 or 3, co-simulation or model exchange) with FMPy (BSD-2-Clause): a plant model exported from Modelica, Simulink or another tool, for a digital twin or beside a physics.run. stop_time (and start_time, default 0) bound the run; step is the output interval (default the FMU's own step size, times the least whole number that keeps 500 rows; 1/500 of the run when it declares none). inputs is an optional CSV: time first, then one column per FMU input. start_values sets parameters and start states by name; outputs names the variables to record (default every output). Writes out/rows.csv (time and every recorded variable) and out/fmu.json (FMI version, kinds, variables with causality and unit, the settings, each output's final, minimum and maximum). An FMU with no binary for linux64 (and no source code) refuses by name. Fit it to a log with physics.fit or measure.trajectory. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for simulating an existing FMU plant model. Not for writing an FMU: use export.fmu.

## Choice

- Best for: simulating an existing FMU plant model
- Not for: writing an FMU
- Instead: `export.fmu`
- Costs: cpu on cpu, start 45.0 s, 2 s per call (estimate)
- Limits: An FMU with no binary for linux64 (and no source code) refuses by name; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['fmu.run'] guidance
- Evidence (costs, estimate): design estimate, not a live call: depends on the model; a small plant runs in seconds
- Evidence (limits, row): ops.py OPS['fmu.run'] params and guidance
- Evidence (instead, row): ops.py OPS['export.fmu'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row fmu.run: writes out/fmu.json
- uses [fmpy](../tool/fmpy.md) (`tool:fmpy`): ops.py row fmu.run: its guidance names fmpy

## Linked from

- [render-box-digital-twin](../skill/render-box-digital-twin.md) (`skill:render-box-digital-twin`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Functional Mock-up Interface standard (FMI 2.0 and 3.0)](https://fmi-standard.org/) · Reviewed 2026-12-14 · fmu.run reads the FMU's modelDescription.xml and simulates it through the FMI calls FMPy makes.
  **Limit** · An FMU runs only where it carries a binary for the machine's platform (linux64 here) or source code; solver choice for model exchange is FMPy's default.
