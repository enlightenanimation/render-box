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

Measures how far a candidate motion is from a target motion, as a run record (out/metrics.json, studio.report.v1) world_compare can rank by and a training run can read as its reward. target and candidate are each a physics.run or physics.batch out/rows.npz (needs model, the MJCF .xml, to replay; target_row and candidate_row, default 0) or a render.tracks.v1 .json; points are matched by name (bodies, or tracks), and the candidate is read at the target's times. Blockers: finite (every position a number), matched (at least one point in both) and rms_m, the root-mean-square of the mean matched distance a sample, at most tolerance_m (default 0.01 m); warning: max_m at most three times that. The score is 1 at no residual, falling to 0 at the tolerance. physics.fit writes the same report of its fitted run. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for distance from a target motion, as a reward. Not for forces behind a motion: use measure.dynamics.

## Choice

- Best for: distance from a target motion, as a reward
- Not for: forces behind a motion
- Instead: `measure.dynamics`
- Costs: cpu on cpu, start 45.0 s, 2.0 s per call (estimate)
- Limits: finite (every position a number), matched (at least one point in both) and rms_m, the root-mean-square of the mean matched distance a sample; max_m at most three times that; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['measure.trajectory'] guidance
- Evidence (costs, estimate): design estimate: one replay of each rows.npz in MuJoCo C's kinematics, then arithmetic over the samples
- Evidence (limits, row): ops.py OPS['measure.trajectory'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.dynamics'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.trajectory: writes out/metrics.json

## Linked from

- [Draw motion diagrams on the start image](../method/draw-motion-diagrams-on-the-start-image.md) (`method:draw-motion-diagrams-on-the-start-image`) uses this
- [render-box-benchmark-environments](../skill/render-box-benchmark-environments.md) (`skill:render-box-benchmark-environments`) uses this
- [render-box-benchmark-task-with-verifier](../skill/render-box-benchmark-task-with-verifier.md) (`skill:render-box-benchmark-task-with-verifier`) uses this
- [render-box-digital-twin](../skill/render-box-digital-twin.md) (`skill:render-box-digital-twin`) uses this
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-hardware-design-check](../skill/render-box-hardware-design-check.md) (`skill:render-box-hardware-design-check`) uses this
- [render-box-imitation-learning-and-small-vision-language-action-policies](../skill/render-box-imitation-learning-and-small-vision-language-action-policies.md) (`skill:render-box-imitation-learning-and-small-vision-language-action-policies`) uses this
- [render-box-mapping-localisation-and-navigation](../skill/render-box-mapping-localisation-and-navigation.md) (`skill:render-box-mapping-localisation-and-navigation`) uses this
- [render-box-motion-planning-and-inverse-kinematics](../skill/render-box-motion-planning-and-inverse-kinematics.md) (`skill:render-box-motion-planning-and-inverse-kinematics`) uses this
- [render-box-parameter-sweep-robustness-and-design-optimisation](../skill/render-box-parameter-sweep-robustness-and-design-optimisation.md) (`skill:render-box-parameter-sweep-robustness-and-design-optimisation`) uses this
- [render-box-policy-or-controller-evaluation](../skill/render-box-policy-or-controller-evaluation.md) (`skill:render-box-policy-or-controller-evaluation`) uses this
- [render-box-real-to-sim-reconstruction](../skill/render-box-real-to-sim-reconstruction.md) (`skill:render-box-real-to-sim-reconstruction`) uses this
- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`) uses this
- [render-box-reinforcement-learning-policy](../skill/render-box-reinforcement-learning-policy.md) (`skill:render-box-reinforcement-learning-policy`) uses this
- [render-box-robot-or-mechanism-model](../skill/render-box-robot-or-mechanism-model.md) (`skill:render-box-robot-or-mechanism-model`) uses this
- [render-box-ros-2-and-robot-software-integration](../skill/render-box-ros-2-and-robot-software-integration.md) (`skill:render-box-ros-2-and-robot-software-integration`) uses this
- [render-box-scene-and-task-environment](../skill/render-box-scene-and-task-environment.md) (`skill:render-box-scene-and-task-environment`) uses this
- [render-box-scripted-controller-and-trajectory](../skill/render-box-scripted-controller-and-trajectory.md) (`skill:render-box-scripted-controller-and-trajectory`) uses this
- [render-box-sensor-simulation](../skill/render-box-sensor-simulation.md) (`skill:render-box-sensor-simulation`) uses this
- [render-box-sim-ready-asset-preparation](../skill/render-box-sim-ready-asset-preparation.md) (`skill:render-box-sim-ready-asset-preparation`) uses this
- [render-box-sim-to-real-preparation](../skill/render-box-sim-to-real-preparation.md) (`skill:render-box-sim-to-real-preparation`) uses this
- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this
- [render-box-system-identification-and-parameter-fitting](../skill/render-box-system-identification-and-parameter-fitting.md) (`skill:render-box-system-identification-and-parameter-fitting`) uses this
- [render-box-teleoperation-and-demonstration-data](../skill/render-box-teleoperation-and-demonstration-data.md) (`skill:render-box-teleoperation-and-demonstration-data`) uses this
- [render-box-validation-against-experiment-or-theory](../skill/render-box-validation-against-experiment-or-theory.md) (`skill:render-box-validation-against-experiment-or-theory`) uses this
- [Articulated objects and furniture](../system/articulated-objects-and-furniture.md) (`system:articulated-objects-and-furniture`) uses this
- [Factory cell, conveyor and warehouse](../system/factory-cell-conveyor-and-warehouse.md) (`system:factory-cell-conveyor-and-warehouse`) uses this
- [Humanoid](../system/humanoid.md) (`system:humanoid`) uses this
- [Rigid bodies and contact](../system/rigid-bodies-and-contact.md) (`system:rigid-bodies-and-contact`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [NumPy one-dimensional interpolation and boundary values](https://numpy.org/doc/stable/reference/generated/numpy.interp.html) · Reviewed 2026-12-12 · measure.trajectory matches point names and linearly interpolates each candidate coordinate at target times. It computes RMS over per-sample mean matched-point distance in metres against tolerance_m.
  **Limit** · NumPy holds endpoint values beyond the sampled interval by default. Check time overlap, matching IDs and the selected candidate_row and target_row. This is not time warping.
