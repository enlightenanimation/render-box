# real2sim.fit_light

Render Box operation · `op:real2sim.fit_light`

Each light's power, and optionally its colour, that make the scene's render match the filmed frame: light adds, so this is one bounded linear least squares (SciPy's BVLS), not a render loop.

- Source: ops.py (OPS['real2sim.fit_light'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: estimate illumination, light fitting, real2sim.fit_light, 光照拟合

## Guidance

Each light's power, and optionally its colour, that make the scene's render match the filmed frame: light adds, so this is one bounded linear least squares (SciPy's BVLS), not a render loop. Render the scene once per light with that light alone (blender.render, format OPEN_EXR, at the reference frame's camera and size) and name those renders as basis, the lights' names in the same order as lights (1 to 16), the world lit by nothing else as ambient (optional, an .exr) and a .png mask of the pixels to fit (optional: leave out the windows and what the scene does not model). reference is the filmed frame: a linear .exr, or a picture decoded through the sRGB curve; pixels at 0.98 or brighter are clipped and left out. Each gain is between 0 and max_gain (100); colour (false) solves red, green and blue apart and gives each light's tint and its colour temperature. Writes out/lights.json (render.real2sim.lights.v1: multiply each light's energy by its gain, and with colour set its colour; exposure_stops, the one camera exposure that moves them all), out/fit.png (reference, model and their difference), out/report.json and out/metrics.json: blockers pixels (min_pixels 1,000) and rel_rmse (the model's RMS error over the reference's RMS, tolerance 0.1); warnings conditioned (two lights this view cannot tell apart) and bound (a gain at 0 or max_gain). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world source. Kept in a world, its outputs are source that people and agents go on editing; a merge merges them by unit or by line. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [scipy](../tool/scipy.md) (`tool:scipy`): ops.py row real2sim.fit_light: its guidance names scipy

## Linked from

- [render-box-real2sim](../skill/render-box-real2sim.md) (`skill:render-box-real2sim`) uses this
- [openexr](../tool/openexr.md) (`tool:openexr`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [SciPy bounded-variable linear least squares](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.lsq_linear.html) · Reviewed 2026-12-12 · real2sim.fit_light solves nonnegative gains up to max_gain with method bvls from aligned basis renders. With colour enabled it solves each channel separately. Keep mask and min_pixels with the result.
  **Limit** · Light contributions must add in the working space. Correlated light bases can fit the same pixels with different powers. Check conditioning and residuals before trusting individual gains.
