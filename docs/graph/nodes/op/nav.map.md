# nav.map

Render Box operation · `op:nav.map`

Maps and localises a robot in a 2D floor plan, NumPy on CPU.

- Source: ops.py (OPS['nav.map'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: nav.map, 占据栅格建图与定位

## Guidance

Maps and localises a robot in a 2D floor plan, NumPy on CPU. nav is a render.nav.v1 .json with a method: scan (a world {"area": [x0, y0, x1, y1], "obstacles": [{"box": [x0, y0, x1, y1]} | {"center", "radius"}]} and poses [[x, y, yaw]] or trace, vehicle.run's out/rows.npz: exact beams with seeded range_sd and odometry with seeded odom_sd, written to out/scans.npz); occupancy (scans: a log-odds occupancy grid at resolution, each scan first matched to the map so far by a correlative search in window, which corrects the odometry; with the world it scores iou and precision and the corrected poses' pose_error_rms_m); localise (scans and the world as the known map: Monte Carlo localisation with particles, a likelihood field, low-variance resampling, from start and start_sd or global; pose_error_final_m, converged). Writes out/scans.npz, out/map.npz or out/poses.json, and out/metrics.json with pass. Repeats to the bit by seed. lanes (params.grid, a .npz of intensity, origin and cell: a top-down intensity grid from a point cloud or an orthophoto, with mask boxes over moving traffic): painted marks, dashes chained into lines, a cubic along each, and a centreline between neighbours a lane width apart, in out/lanes.json; with truth_centers it scores center_error_mean_m. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for 2D robot mapping and localisation. Not for motion planning: use plan.motion.

## Choice

- Best for: 2D robot mapping and localisation
- Not for: motion planning
- Instead: `plan.motion`
- Costs: cpu on cpu, start 45.0 s, 10.0 s per call (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['nav.map'] guidance
- Evidence (costs, estimate): estimate from a Mac run, 14 Dec 2026: 119 scans of 180 beams cast in 0.05 s, mapped with scan matching in 3 s, localised with 3,000 particles in 0.7 s
- Evidence (limits, row): ops.py OPS['nav.map'] params and guidance
- Evidence (instead, row): ops.py OPS['plan.motion'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row nav.map: writes out/poses.json
- uses [boxes](../tool/boxes.md) (`tool:boxes`): ops.py row nav.map: its guidance names boxes
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row nav.map: its guidance names numpy

## Linked from

- [render-box-mapping-localisation-and-navigation](../skill/render-box-mapping-localisation-and-navigation.md) (`skill:render-box-mapping-localisation-and-navigation`) uses this
- [render-box-motion-planning-and-inverse-kinematics](../skill/render-box-motion-planning-and-inverse-kinematics.md) (`skill:render-box-motion-planning-and-inverse-kinematics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Real-Time Correlative Scan Matching](https://doi.org/10.1109/ROBOT.2009.5152375) · Reviewed 2026-12-14 · nav.map's occupancy method corrects each pose by a correlative search of the scan against the map so far, the matcher this paper describes, at one resolution.
  **Limit** · Scans come from a 2D plan of boxes and circles with Gaussian range noise: no dynamic obstacles, glass or multipath. The matcher searches one fixed window, so a large drift between scans is not recovered.
- [Monte Carlo Localization for Mobile Robots](https://doi.org/10.1109/ROBOT.1999.772544) · Reviewed 2026-12-14 · nav.map's localise method is particle-filter localisation with odometry motion noise and resampling as in this paper.
  **Limit** · A likelihood field from the true plan is used; a map built by the occupancy method must be passed back as a plan by hand. A symmetric world can keep two modes.
- [Real time detection of lane markers in urban streets](https://doi.org/10.1109/IVS.2008.4621152) · Reviewed 2026-12-14 · nav.map's lanes method finds bright painted marks on a top-down view and fits a curve to each line, the pipeline this paper describes on an inverse-perspective image.
  **Limit** · Marks are found by a global brightness threshold on a top-down grid; worn paint, shadows and crossings are not modelled, and the camera-to-ground transform is the caller's.
