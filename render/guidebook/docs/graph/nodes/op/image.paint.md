# image.paint

Render Box operation · `op:image.paint`

Repaints a picture as layered brush strokes, in our own numpy and Pillow code after Hertzmann's curved-stroke method, with no trained weights.

- Source: ops.py (OPS['image.paint'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.paint, 笔触重绘

## Guidance

Repaints a picture as layered brush strokes, in our own numpy and Pillow code after Hertzmann's curved-stroke method, with no trained weights. brushes lists the radii in px, largest first (default 32, 16, 8, 4): the largest lays the picture in, and each smaller one paints only where the painting still differs from the picture blurred to its size by more than error_threshold (default 50, of 765; higher leaves more of the large strokes showing). A stroke takes the picture's colour where it starts and follows the edge for stroke_min to stroke_max steps (default 4 to 16); curvature (0 to 1, default 1) is how freely it bends. The same picture, settings and seed (default 0) give the same strokes. Writes out/painted.png at the picture's size, up to 1920x1080, and out/strokes.json: each stroke's radius, colour and points in painting order, and mean_error, how far the painting is from the picture. Alpha is dropped. For a paint-on reveal, draw the stroke list in order in a page and capture it with web.capture; for video, paint a held frame, not every frame, or the strokes swim. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for repainting a picture as brush strokes. Not for watercolour washes: use image.watercolour.

## Choice

- Best for: repainting a picture as brush strokes
- Not for: watercolour washes
- Instead: `image.watercolour`
- Costs: cpu on cpu, start 45.0 s, 40 s per call (estimate)
- Limits: png at the picture's size, up to 1920x1080, and out/strokes; each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['image.paint'] guidance
- Evidence (costs, estimate): design estimate, not a live call: at 1920x1080 about a hundred thousand strokes, each a Pillow line
- Evidence (limits, row): ops.py OPS['image.paint'] params and guidance
- Evidence (instead, row): ops.py OPS['image.watercolour'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row image.paint: writes out/strokes.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row image.paint: writes out/painted.png
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row image.paint: its guidance names numpy
- uses [pillow](../tool/pillow.md) (`tool:pillow`): ops.py row image.paint: its guidance names Pillow

## Linked from

- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-layout](../skill/render-studio-layout.md) (`skill:render-studio-layout`) uses this
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`) uses this
- [Oil pastel on dark paper](../style/crayon-and-oil-pastel--oil-pastel-on-dark-paper.md) (`style:crayon-and-oil-pastel/oil-pastel-on-dark-paper`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Hertzmann: Painterly rendering with curved brush strokes of multiple sizes](https://doi.org/10.1145/280814.280951) · Reviewed 2026-12-13 · image.paint follows the paper's method in our own code: layers from large to small brushes, each stroke following the picture's edges and painted only where the painting still differs.
  **Limit** · It is a stroke filter, not a painter: it has no notion of subject, and small error thresholds give a picture that looks blurred and sharpened, not painted.
