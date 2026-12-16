# sensor.simulate

Render Box operation · `op:sensor.simulate`

Turns a MuJoCo model's ideal sensor readings into what a real sensor would report, and scans the scene with a lidar.

- Source: ops.py (OPS['sensor.simulate'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: sensor.simulate, 传感器噪声模拟

## Guidance

Turns a MuJoCo model's ideal sensor readings into what a real sensor would report, and scans the scene with a lidar. model is the MJCF .xml (its meshes as further inputs); trace is out/rows.npz of physics.run (row picks the row, default 0), and without it the model's initial state is read once. Every sensor the model declares (or those named in sensors) is read at each sample, then, in this order: delayed by delay_s (the reading at time t is the ideal one at t - delay_s, by interpolation), offset by a bias drawn once a sensor from bias_std, given white noise of noise_std (one number, or one a sensor in the order of sensors), rounded to quantise, and with the share dropout of samples lost, which repeat the last one that arrived. lidar_site names a site: a fan of beams (default 360) over fov_deg (default 360, about the site's z axis, from its x axis) and rings (default 1) over vertical_fov_deg (default 30) is cast with MuJoCo's ray caster against every geom but the site's own body; a range outside range_min to range_max (0.05 to 30 m) is 0, no return; range_std adds noise and dropout drops beams. Everything random comes from seed, so the same call gives the same bytes. out/sensors.npz holds t, ideal and measured [sample, number], and with a lidar lidar_ideal, lidar and lidar_geom [sample, ring, beam] with the angles in degrees; out/sensors.json names each sensor's columns, its bias and the error it was given. Readings come from the stored positions and velocities: an accelerometer, force or torque sensor is right only when ctrl is the control that was held. Camera pictures and masks are dataset.labels. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for realistic sensor readings and lidar. Not for tactile pads: use tactile.patch.

## Choice

- Best for: realistic sensor readings and lidar
- Not for: tactile pads
- Instead: `tactile.patch`
- Costs: cpu on cpu, start 45.0 s, 2.0 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['sensor.simulate'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one mj_forward a sample and one ray a beam; MuJoCo casts hundreds of thousands of rays a second at a scene of boxes on one cor
- Evidence (limits, row): ops.py OPS['sensor.simulate'] params and guidance
- Evidence (instead, row): ops.py OPS['tactile.patch'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row sensor.simulate: writes out/sensors.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row sensor.simulate: its guidance names mujoco

## Linked from

- [render-box-sensor-simulation](../skill/render-box-sensor-simulation.md) (`skill:render-box-sensor-simulation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo API reference: ray casting](https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html#ray-casting) · Reviewed 2026-12-14 · sensor.simulate casts a lidar's beams with mj_multiRay from a site and reads the model's own sensors from sensordata after mj_forward.
  **Limit** · The noise model is white noise, a constant bias, a quantisation step, a transport delay and lost samples. It has no bias drift, no temperature effect, no lens or rolling-shutter model and no lidar intensity, and its numbers are the caller's, not a named device's.
