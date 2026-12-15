# image.hatch

Render Box operation · `op:image.hatch`

Turns tone into pen hatching, in numpy on CPU: the pen-and-ink and engraving pass for rendered or drawn frames.

- Source: ops.py (OPS['image.hatch'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.hatch, 钢笔排线

## Guidance

Turns tone into pen hatching, in numpy on CPU: the pen-and-ink and engraving pass for rendered or drawn frames. frames names 1 to 120 pictures of one size, in order. Lines run spacing px apart (default 6) at angle degrees (default 45). A darker tone widens the lines; layers (1 to 4, default 3) is how many directions the darkest tone gets: the first, its cross at 90 degrees, then the two diagonals between, each starting where the tone passes one more equal step. weight (default 0.6) is the widest a line grows, as a share of spacing: with layers 1 and weight 1 the share of ink equals the tone's darkness. colours lists the ink then the paper (#rrggbb each; default black on white). The pattern is fixed to the pixel grid, so an animation's lines stay still while the tone moves under them. Lines are straight: they do not bend round the form. Tone is the picture's stored luma, so grade first and render a clean tone pass (no texture noise) for even lines. Alpha is kept. On video use spacing 6 or more at 1080p so the lines survive the encode. Writes out/frames/0001.png and on, and out/hatch.json (the angles and each frame's share of ink). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for pen hatching from tone. Not for lines following a direction field as SVG: use image.streamlines.

## Choice

- Best for: pen hatching from tone
- Not for: lines following a direction field as SVG
- Instead: `image.streamlines`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per image (estimate)
- Limits: frames names 1 to 120 pictures of one size, in order; layers (1 to 4, default 3) is how many directions the darkest tone gets; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['image.hatch'] guidance
- Evidence (costs, estimate): design estimate, not a live call: up to four numpy line patterns a 1080p frame
- Evidence (limits, row): ops.py OPS['image.hatch'] params and guidance
- Evidence (instead, row): ops.py OPS['image.streamlines'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row image.hatch: its guidance names numpy

## Linked from

- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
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
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Praun, Hoppe, Webb and Finkelstein, Real-Time Hatching (SIGGRAPH 2001)](https://hhoppe.com/proj/hatching/) · Reviewed 2026-12-14 · image.hatch takes the paper's idea of tone levels that nest: each darker step keeps the lines of the lighter one and adds a direction. The line patterns are Render Box's own numpy code.
  **Limit** · The paper draws hatching that follows a surface's curvature from stroke textures; image.hatch draws straight lines from tone alone and does not follow the form.
