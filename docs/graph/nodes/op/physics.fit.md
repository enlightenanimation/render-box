# physics.fit

Render Box operation · `op:physics.fit`

Move like this: finds the values of a MuJoCo model's parameters, within bounds, that make its own run match a target motion, by bounded least squares (MuJoCo's minimize, Levenberg-Marquardt), on CPU.

- Source: ops.py (OPS['physics.fit'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: fit physical parameters, physics.fit, system identification, 物理参数拟合

## Guidance

Move like this: finds the values of a MuJoCo model's parameters, within bounds, that make its own run match a target motion, by bounded least squares (MuJoCo's minimize, Levenberg-Marquardt), on CPU. model is the MJCF .xml; target is a physics.run or physics.batch out/rows.npz (target_row, default 0: every body's centre of mass a sample) or a render.tracks.v1 .json (crowd.run's or a tracked clip's points, each matched to the model's site, else body, of that name); fit is a .json listing [{"name", "lo", "hi", "init"}], at most 16, a name one of body_mass:<body>, geom_friction:<geom>, joint_damping:<joint>, joint_stiffness:<joint>, joint_armature:<joint>, joint_frictionloss:<joint>, gravity_z and qvel0:<joint> (a throw's start speed). The run starts from the target's first state (rows.npz) or the model's keyframe 0 and samples at the target's times, which must fall on the model's timestep. max_evals (300, at most 2,000) bounds the runs. Writes out/fit.json (each value, the evaluations, the cost each iteration), out/model_fit.xml (the model with the fitted values: run it with physics.run), out/rows.npz (the fitted run, physics.run's form), out/report.json, and out/metrics.json, measure.trajectory's report of the fitted run: the residual a sample is the mean distance between matched points, rms_m within tolerance_m (0.01 m) is the blocker, and the score (1 at no residual, 0 at the tolerance) is a reward a training run reads. A check rides with it: the fitted run at half the timestep must stay near the fitted run (dt_half_m), so a fit that only matches through too large a step is warned. Serial, so the same call repeats to the bit. State: world source. Kept in a world, its outputs are source that people and agents go on editing; a merge merges them by unit or by line.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row physics.fit: writes out/fit.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row physics.fit: its guidance names mujoco

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo bounded nonlinear least-squares implementation](https://github.com/google-deepmind/mujoco/blob/main/python/mujoco/minimize.py) · Reviewed 2026-12-12 · physics.fit reads parameter bounds from fit and matches target positions with mujoco.minimize.least_squares. Keep target_row, max_evals and tolerance_m with the fitted model.
  **Limit** · A small residual can admit several parameter sets. The worker also compares a half-timestep run. Test a distinct trajectory before generalizing.
