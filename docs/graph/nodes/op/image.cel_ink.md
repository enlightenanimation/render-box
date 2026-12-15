# image.cel_ink

Render Box operation · `op:image.cel_ink`

Turns a soft render or drawing into cel tones with ink lines, in our own numpy and Pillow code: the toon, anime, comic and cut-out look on any route, Cycles included, where Freestyle lines or Shader to RGB are missing.

- Source: ops.py (OPS['image.cel_ink'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.cel_ink, 赛璐璐描线上色

## Guidance

Turns a soft render or drawing into cel tones with ink lines, in our own numpy and Pillow code: the toon, anime, comic and cut-out look on any route, Cycles included, where Freestyle lines or Shader to RGB are missing. Each region (an object or material) gets tones (2 by default, 3, or 0 to keep its shading) as flat fills: the lit colour, and a shadow moved shadow_shift degrees toward blue (default 15) with saturation up and value times 0.68, not a darker grey. Lines (line_px, default 2.5 at 1080p, scaled with the picture) go on every region edge, silhouette times wider (default 1.5) where a region meets the background; line_colour is tint (60 % darker than the fill beside it, the anime line) or an rrggbb colour without the # (141414 for toon). regions names a matte of flat colours, one an object or material (a Blender object-ID render: emission, one sample, filter size 0), so edges are exact; without it regions come from the picture's hue and saturation, so a shadow stays inside its material. keep_background (default true) leaves the region touching the border as it is, for a painted plate. Writes out/cel_ink.png and out/cel_ink.json (regions, the ink and silhouette shares). Up to 3840x2160; for a film run it on each frame with the same settings. Check the result with measure.grade style toon-and-cel or anime. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for cel tones and ink lines on a soft render. Not for locking a sequence to one palette: use image.palette_lut.

## Choice

- Best for: cel tones and ink lines on a soft render
- Not for: locking a sequence to one palette
- Instead: `image.palette_lut`
- Costs: cpu on cpu, start 45.0 s, 1 s per image (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['image.cel_ink'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['image.cel_ink'] params and guidance
- Evidence (instead, row): ops.py OPS['image.palette_lut'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row image.cel_ink: writes out/cel_ink.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row image.cel_ink: writes out/cel_ink.png
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row image.cel_ink: its guidance names Blender
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row image.cel_ink: its guidance names numpy
- uses [pillow](../tool/pillow.md) (`tool:pillow`): ops.py row image.cel_ink: its guidance names Pillow

## Linked from

- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Pillow ImageFilter (ModeFilter)](https://pillow.readthedocs.io/en/stable/reference/ImageFilter.html) · Reviewed 2026-12-14 · image.cel_ink cleans its region labels with this filter; tones, the hue-shifted shadow and the ink lines are Render Box's own numpy code.
  **Limit** · Regions read from the picture follow hue and saturation, so two touching objects of one colour share a line only when a regions matte separates them.
