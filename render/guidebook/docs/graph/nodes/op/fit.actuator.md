# fit.actuator

Render Box operation · `op:fit.actuator`

Fits an actuator to several logs at once, beside physics.fit (which fits a whole model's parameters).

- Source: ops.py (OPS['fit.actuator'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: actuator delay, actuator gain fit, fit.actuator, motor latency, 执行器延迟辨识

## Guidance

Fits an actuator to several logs at once, beside physics.fit (which fits a whole model's parameters). logs is a render.actuator_logs.v1 .json: logs [{t, u (command), q (measured joint), v0}], a model {kind servo (torque = kp (u delayed - q) - kd v) or torque (torque = gain x u delayed), and each of gain, kp, kd, delay_s, inertia, damping, friction, limit either a number held or {"bounds": [low, high]} fitted}, and couplings [{joint, follows}] fitted by least squares from logs carrying joints {name: samples} (a tendon finger's distal joint following the middle one). The command is read delay_s earlier; the joint moves under the torque, clipped at limit, less viscous and Coulomb friction, at substeps (2) a sample. Nelder-Mead runs from three starts for up to max_evals (400) replays (log-spaced when bounds span 100 times); holdout lists log indices scored apart. Measures: evals, fitted, train_rms, holdout_rms, log_rms and couplings (ratio, offset, rms); verdict pass needs train_rms within tolerance (0.02, units of q), held-out logs within twice it and couplings within it. Writes out/fit.json (the model to carry into physics.run's actuators), the modelled and logged joints in out/rows.npz, out/measures.json and out/report.json. With inertia held, gains read per unit of that inertia. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for fitting one actuator model to several logs. Not for a whole model's parameters: use physics.fit.

## Choice

- Best for: fitting one actuator model to several logs
- Not for: a whole model's parameters
- Instead: `physics.fit`
- Costs: cpu on cpu, start 45.0 s, 2.0 s per call (estimate)
- Limits: Nelder-Mead runs from three starts for up to max_evals (400) replays (log-spaced when bounds span 100 times); wall 900 s
- Evidence (best_for, row): ops.py OPS['fit.actuator'] guidance
- Evidence (costs, estimate): design estimate: one Nelder-Mead step replays every training log
- Evidence (limits, row): ops.py OPS['fit.actuator'] params and guidance
- Evidence (instead, row): ops.py OPS['physics.fit'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row fit.actuator: writes out/fit.json

## Linked from

- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Sim-to-Real: Learning Agile Locomotion For Quadruped Robots](https://arxiv.org/abs/1804.10332) · Reviewed 2026-12-14 · fit.actuator identifies the actuator model and command latency this paper found necessary for a simulated quadruped's gaits to transfer to the robot.
  **Limit** · A delayed servo with friction is a simple model; an actuator network fitted to rich logs captures more of a geared motor's behaviour.
- [A simplex method for function minimization](https://doi.org/10.1093/comjnl/7.4.308) · Reviewed 2026-12-14 · fit.actuator searches the bounded actuator parameters with this simplex method, from three starts.
  **Limit** · Nelder-Mead finds a local minimum; widely spaced starts and sensible bounds matter.
