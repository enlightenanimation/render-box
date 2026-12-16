# export.fmu

Render Box operation · `op:export.fmu`

Writes a linear state-space model as an FMI 2.0 co-simulation FMU with C sources.

- Source: ops.py (OPS['export.fmu'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: export.fmu, 导出功能模型单元

## Guidance

Writes a linear state-space model as an FMI 2.0 co-simulation FMU with C sources. model is a .json {A, B, C, D, dt, continuous, inputs, outputs, x0}: discrete x[k+1] = A x + B u, y = C x + D u at dt, or continuous (discretised here by zero-order hold). out/model.fmu holds modelDescription.xml and sources/model.c, which declares its own FMI types and compiles alone (FMPy compiles and validates a source FMU); communication steps are whole multiples of dt. out/reference.csv is the same model's response to a unit step on every input for steps (100) steps, to check the FMU against; out/report.json gives the GUID and sha256. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a linear state-space model as an FMI 2.0 FMU. Not for simulating an existing FMU: use fmu.run.

## Choice

- Best for: a linear state-space model as an FMI 2.0 FMU
- Not for: simulating an existing FMU
- Instead: `fmu.run`
- Costs: cpu on cpu, start 45.0 s, 1.0 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['export.fmu'] guidance
- Evidence (costs, estimate): design estimate, not a live call: a text file and a short NumPy simulation
- Evidence (limits, row): ops.py OPS['export.fmu'] params and guidance
- Evidence (instead, row): ops.py OPS['fmu.run'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row export.fmu: writes out/report.json
- uses [fmpy](../tool/fmpy.md) (`tool:fmpy`): ops.py row export.fmu: its guidance names fmpy

## Linked from

- [render-box-ros-2-and-robot-software-integration](../skill/render-box-ros-2-and-robot-software-integration.md) (`skill:render-box-ros-2-and-robot-software-integration`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Functional Mock-up Interface 2.0 standard](https://fmi-standard.org/docs/2.0/) · Reviewed 2026-12-14 · export.fmu writes modelDescription.xml and C sources implementing the co-simulation functions of FMI 2.0.
  **Limit** · A linear state-space model only; the FMU holds sources, not compiled binaries, so the importing tool compiles it.
