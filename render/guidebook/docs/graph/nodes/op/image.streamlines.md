# image.streamlines

Render Box operation · `op:image.streamlines`

Hatching that follows a direction field, to out/lines.svg (polylines for a plotter or an engraving look), out/lines.png and out/lines.json.

- Source: ops.py (OPS['image.streamlines'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.streamlines, 流线笔触绘制

## Guidance

Hatching that follows a direction field, to out/lines.svg (polylines for a plotter or an engraving look), out/lines.png and out/lines.json. With no field the lines run along the picture's isophotes, across its smoothed brightness gradient (smooth, default 4 px), so on a shaded render they wrap round the form; field is an .npz holding u and v (a flow or velocity field, frames first or one frame, any size) and the lines follow the flow, streamlines. Darker tones get more layers (default 3), each denser: spacing (default 6 px) is the first layer's gap between lines. Lines stop at their layer's tone and before touching another line. seed fixes the seeds. For straight tone hatching use image.hatch; for a 3D scene's contours add blender.lineart_svg. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for direction-field hatching as plotter SVG. Not for tone hatching on frames: use image.hatch.

## Choice

- Best for: direction-field hatching as plotter SVG
- Not for: tone hatching on frames
- Instead: `image.hatch`
- Costs: cpu on cpu, start 45.0 s, 5 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['image.streamlines'] guidance
- Evidence (costs, estimate): design estimate, not a live call: numpy traces a few thousand lines step by step
- Evidence (limits, row): ops.py OPS['image.streamlines'] params and guidance
- Evidence (instead, row): ops.py OPS['image.hatch'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row image.streamlines: writes out/lines.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row image.streamlines: writes out/lines.png
- uses [SVG](../format/svg.md) (`format:svg`): ops.py row image.streamlines: writes out/lines.svg

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-scientific-dataset-visualization](../skill/render-box-scientific-dataset-visualization.md) (`skill:render-box-scientific-dataset-visualization`) uses this
- [Plotter and geometric line art](../style/plotter-and-geometric-line-art.md) (`style:plotter-and-geometric-line-art`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Jobard and Lefer, Creating evenly-spaced streamlines of arbitrary density (1997)](https://doi.org/10.1007/978-3-7091-6876-9_5) · Reviewed 2026-12-14 · image.streamlines seeds and stops lines by a separation distance, after this method, along isophotes or a given flow field.
  **Limit** · Separation is kept on a coarse grid, so spacing is approximate; no line tapering.
