# image.perspective

Render Box operation · `op:image.perspective`

A painting's or photograph's horizon, focal length and camera tilt from lines parallel in its world, by projective geometry in numpy.

- Source: ops.py (OPS['image.perspective'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.perspective, 画面透视推算

## Guidance

A painting's or photograph's horizon, focal length and camera tilt from lines parallel in its world, by projective geometry in numpy. image names a picture to find them in: its straight edges are grouped by where they meet, written as out/lines.json beside the answer (a hard-edged scene of buildings, rooms or roads reads well; soft or curved edges find too few, so mark them). Or mark them yourself: lines names a render.perspective_lines.v1 JSON file: size [w, h] and groups [{axis, lines [[x1, y1, x2, y2], ...]}], in pixels from the top left. A group holds 2 to 64 lines that are parallel in the painted world; axis x and y are two horizontal directions at right angles (two walls, a road and a kerb across it), up is vertical. Give at least two groups. Writes out/perspective.json: each group's vanishing point and spread_deg (how far its lines miss meeting: under half a degree is a consistent drawing), horizon_y_at_left_and_right, roll_deg, focal_px, fov_x_deg, fov_y_deg and pitch_deg (positive looks down). What the groups cannot fix is null and named in unknown: a one-point view, whose second direction never converges, has a horizon and no focal length. It assumes the lens axis at the picture's middle, which a cropped painting breaks. Give fov_x_deg to image.geometry, and the focal length and pitch to the camera that matte.render or blender.render projects the painting from. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for horizon and focal length from a picture's lines. Not for a filmed plate's camera: use video.camera_solve.

## Choice

- Best for: horizon and focal length from a picture's lines
- Not for: a filmed plate's camera
- Instead: `video.camera_solve`
- Costs: cpu on cpu, start 45.0 s, 2 s per call (estimate)
- Limits: A group holds 2 to 64 lines that are parallel in the painted world; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['image.perspective'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one small numpy solve
- Evidence (limits, row): ops.py OPS['image.perspective'] params and guidance
- Evidence (instead, row): ops.py OPS['video.camera_solve'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row image.perspective: writes out/perspective.json
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row image.perspective: its guidance names numpy

## Linked from

- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-hand-drawn-2d](../skill/render-pipeline-hand-drawn-2d.md) (`skill:render-pipeline-hand-drawn-2d`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-layout](../skill/render-studio-layout.md) (`skill:render-studio-layout`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Vanishing point](https://en.wikipedia.org/wiki/Vanishing_point) · Reviewed 2026-12-13 · image.perspective finds each group's vanishing point by least squares, the horizon through two of them and the focal length from two at right angles, in Render Box's own numpy code.
  **Limit** · It reads no pixels: the caller marks the lines. It assumes the lens axis at the picture's middle and square pixels, and a one-point view fixes no focal length.
