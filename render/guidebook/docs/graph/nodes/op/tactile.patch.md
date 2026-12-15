# tactile.patch

Render Box operation · `op:tactile.patch`

Turns contact forces into a tactile pad's pressure image: each contact's normal force spreads through an elastomer layer as a Gaussian as wide as 0.6 of thickness_m (0.002) and is integrated over each taxel exactly, then latency_s...

- Source: ops.py (OPS['tactile.patch'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: tactile sensor, tactile.patch, touch sensor, 触觉传感器

## Guidance

Turns contact forces into a tactile pad's pressure image: each contact's normal force spreads through an elastomer layer as a Gaussian as wide as 0.6 of thickness_m (0.002) and is integrated over each taxel exactly, then latency_s shifts it, noise_n adds seeded noise and saturation_n clips it. contacts is a render.contacts.v1 .json: {"t": [s, ...], "frames": [[{"p": [x, y] m in the pad's plane, centred, "f": newtons}], ...]}, made by a script from physics.run's contacts or by hand. rows and cols (16 each, at most 4,096 taxels) at pitch_m (0.002). Measures: force_error_max (the clean image's sum against the applied force), cop_error_max_m (its centre of pressure against the contacts'), saturated_share, peak_n; verdict pass needs finite, force conserved within force_tolerance (0.02) and the centre of pressure within one pitch. Writes out/rows.npz (taxels as sensed and clean, applied force), out/measures.json and out/report.json. Repeats to the bit. A layer model, not a finite-element skin: shear and slip are not sensed. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for tactile pad pressure images from contacts. Not for other sensors: use sensor.simulate.

## Choice

- Best for: tactile pad pressure images from contacts
- Not for: other sensors
- Instead: `sensor.simulate`
- Costs: cpu on cpu, start 45.0 s, 1.0 s per call (estimate)
- Limits: rows and cols (16 each, at most 4,096 taxels) at pitch_m (0; wall 600 s
- Evidence (best_for, row): ops.py OPS['tactile.patch'] guidance
- Evidence (costs, estimate): design estimate: one erf a contact and an axis a sample; milliseconds for a 16 x 16 pad over a thousand samples
- Evidence (limits, row): ops.py OPS['tactile.patch'] params and guidance
- Evidence (instead, row): ops.py OPS['sensor.simulate'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row tactile.patch: writes out/measures.json

## Linked from

- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Tactile Image Sensors Employing Camera: A Review](https://doi.org/10.3390/s19183933) · Reviewed 2026-12-14 · tactile.patch renders contact forces as a pressure image through an elastomer layer, as camera-based and resistive tactile pads sense them, with latency, noise and saturation.
  **Limit** · A Gaussian spread stands in for the elastic half-space response; shear, slip and hysteresis are not modelled.
