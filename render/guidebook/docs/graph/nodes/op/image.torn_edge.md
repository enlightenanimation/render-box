# image.torn_edge

Render Box operation · `op:image.torn_edge`

A torn-paper cut-out of a picture's opaque shape (its alpha; image.remove_background makes one), to out/torn.png: a white paper rim rim px wide (default 6) whose edge is torn by fractal noise (roughness, default 0.6), with paper fibre...

- Source: ops.py (OPS['image.torn_edge'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.torn_edge, 撕纸毛边效果

## Guidance

A torn-paper cut-out of a picture's opaque shape (its alpha; image.remove_background makes one), to out/torn.png: a white paper rim rim px wide (default 6) whose edge is torn by fractal noise (roughness, default 0.6), with paper fibre in it and a soft drop shadow shadow px down (default 8). The picture keeps its own pixels inside the tear. out/torn.json gives the margin added on every side and the share of the art kept. For paper-collage and stop-motion explainers: tear each piece once and move the pieces, never re-tear per frame. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a torn-paper rim around a picture's shape. Not for plain alpha masks: use image.cutout.

## Choice

- Best for: a torn-paper rim around a picture's shape
- Not for: plain alpha masks
- Instead: `image.cutout`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['image.torn_edge'] guidance
- Evidence (costs, estimate): design estimate, not a live call: Pillow and numpy noise
- Evidence (limits, row): ops.py OPS['image.torn_edge'] params and guidance
- Evidence (instead, row): ops.py OPS['image.cutout'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row image.torn_edge: writes out/torn.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row image.torn_edge: writes out/torn.png

## Linked from

- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`) uses this
- [Paste-up poster](../style/stencil-and-spray-paint--paste-up-poster.md) (`style:stencil-and-spray-paint/paste-up-poster`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Pillow documentation: ImageFilter](https://pillow.readthedocs.io/en/stable/reference/ImageFilter.html) · Reviewed 2026-12-14 · image.torn_edge grows the alpha with MaxFilter and blurs the shadow with GaussianBlur before noise tears the edge.
  **Limit** · A look, not a paper simulation: fibres are noise, not modelled strands.
