# svg.morph

Render Box operation · `op:svg.morph`

Flattens SVG drawings and morphs one into another, on CPU with NumPy and Pillow.

- Source: ops.py (OPS['svg.morph'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: svg.morph, 矢量形状变形过渡

## Guidance

Flattens SVG drawings and morphs one into another, on CPU with NumPy and Pillow. from (and to) are .svg files: every path (arcs and curves too), rect, circle, ellipse, polygon, polyline and line with a fill becomes straight-edged rings with every transform applied and its fill and opacity resolved, written as out/flat_from.svg (and out/flat_to.svg): one even-odd M/L/Z path a shape that any tool draws the same; strokes without a fill are counted and left out. With to, shapes pair by area order, each ring is resampled to points (default 400) by arc length, wound the same way and started where the two lie closest, so nothing twists; a shape with no partner shrinks to its centre or grows from it. frames (default 24) at fps (default 24), ease smooth (default) or linear, colours blended. Writes out/morph/NNNN.svg a frame, out/morph.mp4 (width default 1080, background rrggbb without the hash or a colour name, default ffffff) and out/report.json (shapes, pairs, frames). Cut the clip into an edit with video.transition or composite it over footage with ffmpeg.run. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for morphing one SVG drawing into another. Not for drawing itself on: use svg.strokes.

## Choice

- Best for: morphing one SVG drawing into another
- Not for: drawing itself on
- Instead: `svg.strokes`
- Costs: cpu on cpu, start 45.0 s, 0.05 s per frame (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['svg.morph'] guidance
- Evidence (costs, estimate): design estimate, not a live call: NumPy moves a few thousand points and Pillow fills them at 2x for each frame
- Evidence (limits, row): ops.py OPS['svg.morph'] params and guidance
- Evidence (instead, row): ops.py OPS['svg.strokes'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row svg.morph: its guidance names numpy
- uses [pillow](../tool/pillow.md) (`tool:pillow`): ops.py row svg.morph: its guidance names Pillow

## Linked from

- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [SVG 1.1 implementation notes, elliptical arc implementation (W3C)](https://www.w3.org/TR/SVG11/implnote.html#ArcImplementationNotes) · Reviewed 2026-12-14 · svg.morph converts every path arc from its endpoint form to centre form by these notes before cutting it into straight segments.
  **Limit** · Strokes are left out rather than outlined; shapes pair by area order, not by meaning.
