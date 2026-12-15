# filter.state

Render Box operation · `op:filter.state`

Filters a table of measurements (a log.read series CSV: t, then columns).

- Source: ops.py (OPS['filter.state'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: filter.state, 状态估计卡尔曼滤波

## Guidance

Filters a table of measurements (a log.read series CSV: t, then columns). model constant_velocity runs a Kalman filter and a Rauch-Tung-Striebel smoother on each column in columns (writes the value, its rate and both smoothed; q is the acceleration noise, r the measurement variance). model planar_odometry runs an extended Kalman filter on x, y, heading and speed driven by the speed and yaw_rate columns (wheel odometry and a gyro) and corrected by the x and y columns where a row has them (r_position, their variance). Writes out/filtered.csv and out/report.json: innovation RMS and mean normalised innovation squared against its expected value, the check that the noise settings fit the data. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for Kalman filtering and smoothing a measured table. Not for reading the log: use log.read.

## Choice

- Best for: Kalman filtering and smoothing a measured table
- Not for: reading the log
- Instead: `log.read`
- Costs: cpu on cpu, start 45.0 s, 1.0 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['filter.state'] guidance
- Evidence (costs, estimate): design estimate, not a live call: a Kalman step is a few small matrix products
- Evidence (limits, row): ops.py OPS['filter.state'] params and guidance
- Evidence (instead, row): ops.py OPS['log.read'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row filter.state: writes out/report.json

## Linked from

- [render-box-digital-twin](../skill/render-box-digital-twin.md) (`skill:render-box-digital-twin`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Rauch, Tung and Striebel (1965), Maximum likelihood estimates of linear dynamic systems](https://doi.org/10.2514/3.3166) · Reviewed 2026-12-14 · filter.state's constant_velocity smoother runs the RTS backward pass over the Kalman filter's estimates.
  **Limit** · The noise settings are the caller's; the mean normalised innovation squared shows whether they fit.
