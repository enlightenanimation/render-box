# thermal.register

Render Box operation · `op:thermal.register`

Lays a thermal camera's whole clip on a heat.grid solve and measures the difference frame by frame (NumPy on CPU), the check a real-to-sim heat model needs.

- Source: ops.py (OPS['thermal.register'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: thermal.register, 热成像视频配准

## Guidance

Lays a thermal camera's whole clip on a heat.grid solve and measures the difference frame by frame (NumPy on CPU), the check a real-to-sim heat model needs. thermal is the clip in degrees C: an .npz {frames [T, H, W], t} or a multi-page .tif mapped from levels to span; marks four pixel points (u, v flat) and grid_marks the same points in metres in the solve's plane; sim heat.grid's rows.npz (row, layer) with cell_m; t_offset shifts the clip's clock. Writes out/registered.npz (measured and simulated on the grid), out/metrics.json (RMS, bias and largest difference a frame in kelvin, the whole clip's RMS, a gain and offset that show an emissivity or calibration error, the marks' reprojection error), out/frames/*.png and out/report.json. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for thermal clips laid on a heat solve. Not for solving heat: use heat.grid.

## Choice

- Best for: thermal clips laid on a heat solve
- Not for: solving heat
- Instead: `heat.grid`
- Costs: cpu on cpu, start 45.0 s, 5.0 s per call (estimate)
- Limits: wall 900 s
- Evidence (best_for, row): ops.py OPS['thermal.register'] guidance
- Evidence (costs, estimate): estimate: a homography and a bilinear sample of every grid cell a frame; a thousand frames of a 100x50 grid in a few seconds
- Evidence (limits, row): ops.py OPS['thermal.register'] params and guidance
- Evidence (instead, row): ops.py OPS['heat.grid'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row thermal.register: writes out/metrics.json
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row thermal.register: its guidance names numpy

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [Thermal and X-ray imaging](../style/thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Hartley and Zisserman, Multiple View Geometry in Computer Vision, chapter 4: estimation of 2D projective transformations](https://www.robots.ox.ac.uk/~vgg/hzbook/) · Reviewed 2026-12-14 · thermal.register maps the solve's grid into each frame by the direct linear transform this chapter gives.
  **Limit** · Four marks on a plane give a homography; a curved part or a lens with strong distortion needs undistorted frames first.
- [Vollmer and Moellmann, Infrared Thermal Imaging: Fundamentals, Research and Applications (2017)](https://doi.org/10.1002/9783527693306) · Reviewed 2026-12-14 · Why a measured-against-simulated gain far from 1 points at emissivity or calibration.
  **Limit** · A camera's reading depends on the surface's emissivity; thermal.register reports the gain it sees but does not correct it.
