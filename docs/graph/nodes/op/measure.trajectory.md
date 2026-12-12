# measure.trajectory

Render Box operation · `op:measure.trajectory`

Measures how far a candidate motion is from a target motion, as a run record (out/metrics.json, studio.report.v1) world_compare can rank by and a training run can read as its reward.

- Source: ops.py (OPS['measure.trajectory'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: compare paths, measure.trajectory, trajectory error, 运动轨迹比较

## Guidance

Measures how far a candidate motion is from a target motion, as a run record (out/metrics.json, studio.report.v1) world_compare can rank by and a training run can read as its reward. target and candidate are each a physics.run or physics.batch out/rows.npz (needs model, the MJCF .xml, to replay; target_row and candidate_row, default 0) or a render.tracks.v1 .json; points are matched by name (bodies, or tracks), and the candidate is read at the target's times. Blockers: finite (every position a number), matched (at least one point in both) and rms_m, the root-mean-square of the mean matched distance a sample, at most tolerance_m (default 0.01 m); warning: max_m at most three times that. The score is 1 at no residual, falling to 0 at the tolerance. physics.fit writes the same report of its fitted run. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.trajectory: writes out/metrics.json

## Linked from

- [Draw motion diagrams on the start image](../method/draw-motion-diagrams-on-the-start-image.md) (`method:draw-motion-diagrams-on-the-start-image`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [NumPy one-dimensional interpolation and boundary values](https://numpy.org/doc/stable/reference/generated/numpy.interp.html) · Reviewed 2026-12-12 · measure.trajectory matches point names and linearly interpolates each candidate coordinate at target times. It computes RMS over per-sample mean matched-point distance in metres against tolerance_m.
  **Limit** · NumPy holds endpoint values beyond the sampled interval by default. Check time overlap, matching IDs and the selected candidate_row and target_row. This is not time warping.
