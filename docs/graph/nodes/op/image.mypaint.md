# image.mypaint

Render Box operation · `op:image.mypaint`

Paints strokes with libmypaint 1.6 (MyPaint's brush engine, ISC) and its brush set (mypaint-brushes 2.0, CC0-1.0): pencils, charcoal, ink pens, markers, airbrush, smudging and wet, watercolour-like brushes, each dab shaped by the...

- Source: ops.py (OPS['image.mypaint'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: MyPaint brushes, MyPaint 笔刷绘制, image.mypaint, natural media strokes
- 'mypaint brushes' also names, in rank order: `repo:mypaint/mypaint-brushes`, `tool:mypaint-brushes`

## Guidance

Paints strokes with libmypaint 1.6 (MyPaint's brush engine, ISC) and its brush set (mypaint-brushes 2.0, CC0-1.0): pencils, charcoal, ink pens, markers, airbrush, smudging and wet, watercolour-like brushes, each dab shaped by the brush's own pressure and speed curves. strokes is a JSON file: {width, height (1 to 8192), background (#rrggbb, default white, or null for transparent), strokes: [{brush (a set name such as classic/pencil, deevad/2B_pencil, ramon/Sketch_1; default the library's plain round brush), color #rrggbb, radius px (0.2 to 200), opacity 0 to 1, settings {libmypaint cname: value}, points [[x, y, pressure 0 to 1, dt s]]}]}, at most 2000 strokes and 200000 points; an unknown brush is refused with the names the image has. background may instead name a picture input of the same size to paint over. The same strokes paint the same pixels. Writes out/painted.png, out/paint_layer.png (the paint alone, with alpha) and out/mypaint.json (strokes, points, inked_pixels, ink_share, brushes). Best for pencil, charcoal, ink and wet-brush marks drawn from stroke paths (a hand-drawn reveal, a sketched storyboard, crayon fills). Not for repainting a photograph or a rendered frame: use image.paint or image.watercolour; not for brushes in a live page: use p5.brush in web.capture. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for natural media strokes: pencil, charcoal, ink and wet brushes. Not for flat vector shapes: use svg.render.

## Choice

- Best for: natural media strokes: pencil, charcoal, ink and wet brushes
- Not for: flat vector shapes
- Instead: `svg.render`
- Costs: cpu on cpu, start 45.0 s, 5 s per call (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['image.mypaint'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['image.mypaint'] params and guidance
- Evidence (instead, row): ops.py OPS['svg.render'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row image.mypaint: writes out/mypaint.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row image.mypaint: writes out/painted.png
- uses [libmypaint](../tool/libmypaint.md) (`tool:libmypaint`): ops.py row image.mypaint: its guidance names libmypaint
- uses [mypaint-brushes](../tool/mypaint-brushes.md) (`tool:mypaint-brushes`): ops.py row image.mypaint: its guidance names mypaint-brushes
- uses [p5.brush](../tool/p5-brush.md) (`tool:p5-brush`): ops.py row image.mypaint: its guidance names p5.brush

## Linked from

- [render-pipeline-hand-drawn-2d](../skill/render-pipeline-hand-drawn-2d.md) (`skill:render-pipeline-hand-drawn-2d`) uses this
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`) uses this
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`) uses this
- [libmypaint](../tool/libmypaint.md) (`tool:libmypaint`) uses this
- [mypaint-brushes](../tool/mypaint-brushes.md) (`tool:mypaint-brushes`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [libmypaint README](https://github.com/mypaint/libmypaint) · Reviewed 2026-12-14 · image.mypaint: the brush library of MyPaint; ISC
  **Limit** · At most 2000 strokes and 200000 points a call.
- [Version the brushes as well?](https://github.com/mypaint/libmypaint/issues/101) · Reviewed 2026-12-14 · image.mypaint: newer brushes crashed an older libmypaint
  **Limit** · At most 2000 strokes and 200000 points a call.
- [Brush setting: offset](https://github.com/mypaint/libmypaint/issues/8) · Reviewed 2026-12-14 · image.mypaint: users ask for more dab offset control
  **Limit** · At most 2000 strokes and 200000 points a call.
