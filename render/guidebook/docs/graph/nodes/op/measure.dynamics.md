# measure.dynamics

Render Box operation · `op:measure.dynamics`

Measures the forces a recorded motion needed: the torque at every joint, its power and work, the contact forces and the push on the base, from a physics.run trace and the model it ran in (MuJoCo inverse dynamics on CPU).

- Source: ops.py (OPS['measure.dynamics'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.dynamics, 关节力矩与接触力测量

## Guidance

Measures the forces a recorded motion needed: the torque at every joint, its power and work, the contact forces and the push on the base, from a physics.run trace and the model it ran in (MuJoCo inverse dynamics on CPU). model is the .xml, trace the rows.npz, row picks one row (0). A joint's limit is its actuator's forcerange, else ctrlrange times gear, or limits, a .json {"<joint>": newton-metres}. Measures per joint peak_Nm, rms_Nm, work_J, limit_Nm and over_limit_share; contact_normal_peak_N, base_force_peak_N and within_limits, the blocker: whether a motor that size can make the motion. A second engine checks it: Pinocchio's recursive Newton-Euler torque from the same MJCF against MuJoCo's rigid-body torque, sample by sample (cross_check: max_gap_Nm, relative_gap, agree within 1e-3; free and ball joints are skipped with the reason). Writes out/dynamics.npz (torque, power, contact and base series), out/metrics.json, out/report.json. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for joint torques and contact forces of a motion. Not for distance to a target motion: use measure.trajectory.

## Choice

- Best for: joint torques and contact forces of a motion
- Not for: distance to a target motion
- Instead: `measure.trajectory`
- Costs: cpu on cpu, start 45.0 s, 5.0 s per call (estimate)
- Limits: wall 900 s
- Evidence (best_for, row): ops.py OPS['measure.dynamics'] guidance
- Evidence (costs, estimate): estimate: one MuJoCo inverse-dynamics pass per recorded sample, well under a second for a 7-joint arm over a thousand samples
- Evidence (limits, row): ops.py OPS['measure.dynamics'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.trajectory'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.dynamics: writes out/metrics.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row measure.dynamics: its guidance names mujoco

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Featherstone, Rigid Body Dynamics Algorithms (2008)](https://doi.org/10.1007/978-1-4899-7560-7) · Reviewed 2026-12-14 · measure.dynamics solves inverse dynamics, the torques a known motion needs, the recursive Newton-Euler problem the book sets out; MuJoCo's mj_inverse computes it with contacts.
  **Limit** · Accelerations come from differencing recorded velocities, so a coarse or noisy trace inflates peak torque; record at the physics step or smooth first.
- [Todorov, Erez and Tassa, MuJoCo: A physics engine for model-based control (2012)](https://doi.org/10.1109/IROS.2012.6386109) · Reviewed 2026-12-14 · The engine whose inverse dynamics with soft contacts measure.dynamics calls; its contact forces are those of the same model physics.run stepped.
  **Limit** · Soft contacts let inverse dynamics spread force differently from a rigid-contact solver; compare contact peaks only between runs of the same model settings.
