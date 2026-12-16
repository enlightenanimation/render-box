# measure.mechanism

Render Box operation · `op:measure.mechanism`

Judges a mechanism's clearances and motors over a motion.

- Source: ops.py (OPS['measure.mechanism'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.mechanism, 机构间隙检查

## Guidance

Judges a mechanism's clearances and motors over a motion. model is the MJCF; rows a physics.run, physics.batch or physics.control out/rows.npz (row, default 0), or none to judge the reference pose alone. limits is a .json {clearance: [{a, b, min_m}], motors: [{joint, stall_torque, no_load_speed, ratio?, efficiency?, continuous_torque?}]}: a and b are geom names or body:<name>. Clearance: the least distance (MuJoCo's mj_geomDistance) between a and b over every sample, at least min_m (negative is overlap). Motors: the joint's torque by inverse dynamics (mj_inverse, accelerations from the sampled speeds) is carried through the gearbox or belt (ratio, default 1, and efficiency, default 1) to the motor, whose speed is the joint's times ratio; blockers: speed at most no_load_speed, curve (the least room under the straight line from stall torque to no-load speed, as a share of stall torque, at least 0) and continuous (the root-mean-square motor torque at most continuous_torque, when given). Units are the model's: N m and rad/s for a hinge, N and m/s for a slide. Writes out/mechanism.json (render.mechanism_check.v1) with each motor's peaks and the time of its least margin. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a mechanism's clearances and motors. Not for free distance checks: use measure.clearance.

## Choice

- Best for: a mechanism's clearances and motors
- Not for: free distance checks
- Instead: `measure.clearance`
- Costs: cpu on cpu, start 45.0 s, 3 s per call (estimate)
- Limits: speed at most no_load_speed, curve (the least room under the straight line from stall torque to no-load speed, as a share of stall torque, a; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['measure.mechanism'] guidance
- Evidence (costs, estimate): design estimate: one inverse-dynamics pass and the named geom distances a sample
- Evidence (limits, row): ops.py OPS['measure.mechanism'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.clearance'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.mechanism: writes out/mechanism.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row measure.mechanism: its guidance names mujoco

## Linked from

- [render-box-hardware-design-check](../skill/render-box-hardware-design-check.md) (`skill:render-box-hardware-design-check`) uses this
- [render-box-robot-or-mechanism-model](../skill/render-box-robot-or-mechanism-model.md) (`skill:render-box-robot-or-mechanism-model`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo API reference: mj_inverse and mj_geomDistance](https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html) · Reviewed 2026-12-14 · measure.mechanism reads joint torques by inverse dynamics and clearances by geom distance at each sample of a run.
  **Limit** · Accelerations come from differentiated sampled speeds, so a coarse stride underestimates peaks; the motor is a straight torque-speed line with no heat model.
