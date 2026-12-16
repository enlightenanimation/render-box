# physics.fit

Render Box operation · `op:physics.fit`

Move like this: finds the values of a MuJoCo model's parameters, within bounds, that make its own run match a target motion, by bounded least squares (MuJoCo's minimize, Levenberg-Marquardt), on CPU.

- Source: ops.py (OPS['physics.fit'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: fit physical parameters, physics.fit, system identification, 物理参数拟合
- 'system identification' also names, in rank order: `skill:render-box-system-identification-and-parameter-fitting`

## Guidance

Move like this: finds the values of a MuJoCo model's parameters, within bounds, that make its own run match a target motion, by bounded least squares (MuJoCo's minimize, Levenberg-Marquardt), on CPU. model is the MJCF .xml; target is a physics.run or physics.batch out/rows.npz (target_row, default 0: every body's centre of mass a sample) or a render.tracks.v1 .json (crowd.run's or a tracked clip's points, each matched to the model's site, else body, of that name); fit is a .json listing [{"name", "lo", "hi", "init"}], at most 16, a name one of body_mass:<body>, geom_friction:<geom>, joint_damping:<joint>, joint_stiffness:<joint>, joint_armature:<joint>, joint_frictionloss:<joint>, gravity_z, qvel0:<joint> (a throw's start speed), actuator_gain:<actuator> (a position servo's kp, its bias kept equal), actuator_damping:<actuator> (its kv), actuator_gear:<actuator> (a rotor's thrust coefficient or a motor constant), actuator_timeconst:<actuator> (a filter actuator's lag: a motor's time constant), tendon_stiffness, tendon_damping and tendon_frictionloss:<tendon>, equality_coef:<equality> (a joint coupling's ratio) and delay (0 to 1 s, how late the recorded commands act). target may instead be a robot log: log.read's .csv table or an .npz of named arrays, t then columns q:<joint>, ctrl:<actuator> and tau:<actuator> (columns, a .json, renames a log's own column names to these): the model replays the recorded commands (or those of controls, a second log) from the logged start and residual joints compares joint positions, torque the actuator forces; a jittered clock is read at the nearest step. logs adds up to seven more recordings fitted together, one parameter set for all: robot logs (chirps of several legs) or motions (several tracked throws: recording n starts from the model's keyframe n, and qvel0:<joint>@<n> is recording n's own start speed). fit.json gives each value's standard error, 95% interval and largest correlation from the Jacobian at the fit, so a parameter the recording cannot see shows. The run starts from the target's first state (rows.npz) or the model's keyframe 0 and samples at the target's times, which must fall on the model's timestep. max_evals (300, at most 2,000) bounds the runs. Writes out/fit.json (each value, the evaluations, the cost each iteration), out/model_fit.xml (the model with the fitted values: run it with physics.run), out/rows.npz (the fitted run, physics.run's form), out/report.json, and out/metrics.json, measure.trajectory's report of the fitted run: the residual a sample is the mean distance between matched points, rms_m within tolerance_m (0.01 m) is the blocker, and the score (1 at no residual, 0 at the tolerance) is a reward a training run reads. A check rides with it: the fitted run at half the timestep must stay near the fitted run (dt_half_m), so a fit that only matches through too large a step is warned. Serial, so the same call repeats to the bit. State: world source. Save only editable source selected for reuse. Merge text by unit or line. Best for fitting a model's parameters to a target motion. Not for one actuator from logs: use fit.actuator.

## Choice

- Best for: fitting a model's parameters to a target motion
- Not for: one actuator from logs
- Instead: `fit.actuator`
- Costs: cpu on cpu, start 45.0 s, 30.0 s per call (estimate)
- Limits: json listing [{"name", "lo", "hi", "init"}], at most 16, a name one of body_mass; logs adds up to seven more recordings fitted together, one parameter set for all; max_evals (300, at most 2,000) bounds the runs; wall 1800 s
- Evidence (best_for, row): ops.py OPS['physics.fit'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 8 Dec 2026: two parameters of a pendulum recovered in 23 evaluations in under a second; an evaluation costs one physics.run of the targ
- Evidence (limits, row): ops.py OPS['physics.fit'] params and guidance
- Evidence (instead, row): ops.py OPS['fit.actuator'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row physics.fit: writes out/fit.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row physics.fit: its guidance names mujoco

## Linked from

- [render-box-benchmark-environments](../skill/render-box-benchmark-environments.md) (`skill:render-box-benchmark-environments`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-digital-twin](../skill/render-box-digital-twin.md) (`skill:render-box-digital-twin`) uses this
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-parameter-sweep-and-design-optimisation](../skill/render-box-parameter-sweep-and-design-optimisation.md) (`skill:render-box-parameter-sweep-and-design-optimisation`) uses this
- [render-box-parameter-sweep-robustness-and-design-optimisation](../skill/render-box-parameter-sweep-robustness-and-design-optimisation.md) (`skill:render-box-parameter-sweep-robustness-and-design-optimisation`) uses this
- [render-box-robot-or-mechanism-model](../skill/render-box-robot-or-mechanism-model.md) (`skill:render-box-robot-or-mechanism-model`) uses this
- [render-box-scripted-controller-and-trajectory](../skill/render-box-scripted-controller-and-trajectory.md) (`skill:render-box-scripted-controller-and-trajectory`) uses this
- [render-box-sim-ready-asset-preparation](../skill/render-box-sim-ready-asset-preparation.md) (`skill:render-box-sim-ready-asset-preparation`) uses this
- [render-box-sim-to-real-preparation](../skill/render-box-sim-to-real-preparation.md) (`skill:render-box-sim-to-real-preparation`) uses this
- [render-box-system-identification-and-parameter-fitting](../skill/render-box-system-identification-and-parameter-fitting.md) (`skill:render-box-system-identification-and-parameter-fitting`) uses this
- [Articulated objects and furniture](../system/articulated-objects-and-furniture.md) (`system:articulated-objects-and-furniture`) uses this
- [Custom mechanism, actuator and home-built robot](../system/custom-mechanism-actuator-and-home-built-robot.md) (`system:custom-mechanism-actuator-and-home-built-robot`) uses this
- [Fixed-base arm and gripper](../system/fixed-base-arm-and-gripper.md) (`system:fixed-base-arm-and-gripper`) uses this
- [Rigid bodies and contact](../system/rigid-bodies-and-contact.md) (`system:rigid-bodies-and-contact`) uses this
- [Soft and continuum robot](../system/soft-and-continuum-robot.md) (`system:soft-and-continuum-robot`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo bounded nonlinear least-squares implementation](https://github.com/google-deepmind/mujoco/blob/main/python/mujoco/minimize.py) · Reviewed 2026-12-12 · physics.fit reads parameter bounds from fit and matches target positions with mujoco.minimize.least_squares. Keep target_row, max_evals and tolerance_m with the fitted model.
  **Limit** · A small residual can admit several parameter sets. The worker also compares a half-timestep run. Test a distinct trajectory before generalizing.
- [Bard, Nonlinear parameter estimation (1974), and the Gauss-Newton covariance](https://doi.org/10.1002/aic.690210140) · Reviewed 2026-12-14 · The standard errors, 95% intervals and correlations physics.fit reports for each fitted parameter.
  **Limit** · Intervals from the Jacobian at the fit assume the residual is near-linear there and the noise even; a strongly correlated pair needs a second recording, not a narrower bound.
