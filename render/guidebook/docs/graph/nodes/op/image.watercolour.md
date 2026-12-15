# image.watercolour

Render Box operation · `op:image.watercolour`

Repaints a still as a watercolour wash, in our own numpy and Pillow code with no trained weights.

- Source: ops.py (OPS['image.watercolour'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.watercolour, 水彩渲染

## Guidance

Repaints a still as a watercolour wash, in our own numpy and Pillow code with no trained weights. flatten (0 to 4, default 2) is how many median passes remove small detail. bleed (0 to 1, default 0.5) wobbles and softens every edge, as pigment runs in wet paper. edge (default 0.5) darkens the border of each colour area, where pigment collects as a wash dries. paper (default 0.4) varies the pigment with a paper grain and a slow turbulence. Edge and paper are one pigment density a pixel, applied with the density formula of Bousseau and others' watercolour paper (2006): more pigment darkens a mid colour and leaves white paper white. seed fixes the grain and the wobble: the same call gives the same pixels. Writes out/watercolour.png and out/watercolour.json (the settings, the density's range, how far edges moved). Up to 3840x2160. For brush strokes use image.paint; for a film run it on each frame with one seed and expect the bleed to hold still while the picture moves under it. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for watercolour washes on a still. Not for brush-stroke painting: use image.paint.

## Choice

- Best for: watercolour washes on a still
- Not for: brush-stroke painting
- Instead: `image.paint`
- Costs: cpu on cpu, start 45.0 s, 6 s per call (estimate)
- Limits: Up to 3840x2160; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['image.watercolour'] guidance
- Evidence (costs, estimate): design estimate, not a live call: median passes, one warp and one numpy pass at 1080p
- Evidence (limits, row): ops.py OPS['image.watercolour'] params and guidance
- Evidence (instead, row): ops.py OPS['image.paint'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row image.watercolour: writes out/watercolour.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row image.watercolour: writes out/watercolour.png
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row image.watercolour: its guidance names numpy
- uses [pillow](../tool/pillow.md) (`tool:pillow`): ops.py row image.watercolour: its guidance names Pillow

## Linked from

- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-layout](../skill/render-studio-layout.md) (`skill:render-studio-layout`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`) uses this
- [Wax resist](../style/crayon-and-oil-pastel--wax-resist.md) (`style:crayon-and-oil-pastel/wax-resist`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Pillow ImageFilter (MedianFilter, GaussianBlur)](https://pillow.readthedocs.io/en/stable/reference/ImageFilter.html) · Reviewed 2026-12-13 · image.watercolour flattens and softens with these filters; the pigment-density formula is from Bousseau, Kaplan, Thollot and Sillion (NPAR 2006), written in Render Box's own numpy code.
  **Limit** · The wash is a filter on a finished picture: it simulates no water flow, and on a film the bleed pattern stays fixed to the frame.
