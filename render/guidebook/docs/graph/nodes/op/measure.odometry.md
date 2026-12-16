# measure.odometry

Render Box operation · `op:measure.odometry`

Measures the odometry and IMU residuals of a differential-drive base (wheeled, or tracked as an equivalent) and fits the values that remove them.

- Source: ops.py (OPS['measure.odometry'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.odometry, 里程计漂移评估

## Guidance

Measures the odometry and IMU residuals of a differential-drive base (wheeled, or tracked as an equivalent) and fits the values that remove them. log is a CSV with a header: t, left and right wheel angles in radians, the true pose x, y, yaw (motion capture or physics.run rows) and optionally gyro_z in rad/s. wheel_radius and track_width are the nominal values. Per interval it fits the left and right wheel radii from the true travel and the track width from the true turn, replays dead reckoning with the nominal and the fitted values, and, with gyro_z, fits the gyro's scale and bias. out/odometry.json gives both replays' end and RMS position error and end yaw error, the fitted values, the improvement, and the gyro residual before and after. A log that never turns, or never drives straight, fails: it cannot separate the wheels. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for wheel odometry and IMU residuals. Not for general state filtering: use filter.state.

## Choice

- Best for: wheel odometry and IMU residuals
- Not for: general state filtering
- Instead: `filter.state`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['measure.odometry'] guidance
- Evidence (costs, estimate): design estimate, not a live call: two small least-squares fits and two replays
- Evidence (limits, row): ops.py OPS['measure.odometry'] params and guidance
- Evidence (instead, row): ops.py OPS['filter.state'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.odometry: writes out/odometry.json

## Linked from

- [render-box-system-identification-and-parameter-fitting](../skill/render-box-system-identification-and-parameter-fitting.md) (`skill:render-box-system-identification-and-parameter-fitting`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Borenstein and Feng, Measurement and correction of systematic odometry errors in mobile robots (IEEE Transactions on Robotics and Automation, 1996)](https://doi.org/10.1109/70.544770) · Reviewed 2026-12-14 · measure.odometry fits the unequal wheel radii and the effective track width that Borenstein and Feng name as the dominant systematic errors.
  **Limit** · Systematic errors of a differential drive only; wheel slip and non-systematic errors stay in the residual.
