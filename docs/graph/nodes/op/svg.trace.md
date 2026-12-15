# svg.trace

Render Box operation · `op:svg.trace`

Traces a raster image to vectors with vtracer: out/trace.svg, colour or binary, spline or polygon paths.

- Source: ops.py (OPS['svg.trace'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: raster to vector, svg.trace, vectorize bitmap, 位图矢量化

## Guidance

Traces a raster image to vectors with vtracer: out/trace.svg, colour or binary, spline or polygon paths. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for raster pictures traced to SVG. Not for 3D scene lines: use blender.lineart_svg.

## Choice

- Best for: raster pictures traced to SVG
- Not for: 3D scene lines
- Instead: `blender.lineart_svg`
- Costs: cpu on cpu, start 45.0 s, 3 s per image (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['svg.trace'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['svg.trace'] params and guidance
- Evidence (instead, row): ops.py OPS['blender.lineart_svg'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [vtracer](../tool/vtracer.md) (`tool:vtracer`): ops.py row svg.trace: its guidance names vtracer

## Linked from

- [ERNIE Unlimited SVG](../model/ernie-unlimited-svg.md) (`model:ernie-unlimited-svg`) alternative to this
- [vpype](../repo/abey79--vpype.md) (`repo:abey79/vpype`) uses this
- [VCode](../repo/csu-jpg--vcode.md) (`repo:csu-jpg/vcode`) alternative to this
- [OmniSVG](../repo/omnisvg--omnisvg.md) (`repo:omnisvg/omnisvg`) alternative to this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Plotter and geometric line art](../style/plotter-and-geometric-line-art.md) (`style:plotter-and-geometric-line-art`) uses this
- [One-line drawing](../style/plotter-and-geometric-line-art--one-line-drawing.md) (`style:plotter-and-geometric-line-art/one-line-drawing`) uses this
- [Stained glass and mosaic](../style/stained-glass-and-mosaic.md) (`style:stained-glass-and-mosaic`) uses this
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [W3C SVG 2 painting specification](https://www.w3.org/TR/SVG2/painting.html) · Reviewed 2026-12-12 · For svg.trace, inspect the SVG fill rules, strokes and joins and use a fixed rasterization scale to compare contours. The call exposes tracing settings such as path_precision.
  **Limit** · Fill rules and stroke joins are evaluation conditions. Boundary overlap can miss filled holes and merged components. Count gaps and enclosed regions separately.
- [VTracer raster-to-SVG Python API](https://github.com/visioncortex/vtracer) · Reviewed 2026-12-12 · svg.trace forwards colormode, mode, filter_speckle and optional precision and curve controls to convert_image_to_svg_py. It fixes the hierarchy to stacked.
  **Limit** · A vectorized contour cannot restore the original font, object identities or scene hierarchy.
