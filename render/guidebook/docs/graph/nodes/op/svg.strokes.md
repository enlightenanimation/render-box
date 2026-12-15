# svg.strokes

Render Box operation · `op:svg.strokes`

Makes a drawing draw itself on, in the order a hand would, in plain Python: the whiteboard and sketch reveal.

- Source: ops.py (OPS['svg.strokes'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: svg.strokes, 矢量笔画描边动画

## Guidance

Makes a drawing draw itself on, in the order a hand would, in plain Python: the whiteboard and sketch reveal. svg is a drawing (paths, lines, polylines, polygons, rects, circles and ellipses, with translate, scale, rotate and matrix transforms; an arc is drawn as a straight line and counted). order pen (the default) starts at the top left and always takes the nearest stroke end next, drawing a stroke backwards when its far end is nearer; order file keeps the file's order. rough (px, default 0) wobbles each stroke sideways, seeded, for a hand-drawn line: 1 to 2 at 1080p. width (default 3) is the pen in px; speed (px a second, default 600) and gap (seconds between strokes, default 0.05) set the timing. A filled shape fades in as its last stroke ends. Writes out/strokes.svg, whose CSS animation draws the strokes (record it with web.capture, or show it in a page), and out/strokes.json (each stroke's order, length, start and seconds, and the total). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for drawings that draw themselves on. Not for tracing rasters: use svg.trace.

## Choice

- Best for: drawings that draw themselves on
- Not for: tracing rasters
- Instead: `svg.trace`
- Costs: cpu on cpu, start 45.0 s, 0.1 s per image (estimate)
- Limits: 1 to 2 at 1080p; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['svg.strokes'] guidance
- Evidence (costs, estimate): design estimate, not a live call: plain Python over a drawing's paths
- Evidence (limits, row): ops.py OPS['svg.strokes'] params and guidance
- Evidence (instead, row): ops.py OPS['svg.trace'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row svg.strokes: writes out/strokes.json
- uses [SVG](../format/svg.md) (`format:svg`): ops.py row svg.strokes: writes out/strokes.svg

## Linked from

- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [Art Nouveau and Deco poster](../style/art-nouveau-and-deco-poster.md) (`style:art-nouveau-and-deco-poster`) uses this
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`) uses this
- [Crayon scribble titles](../style/crayon-and-oil-pastel--crayon-scribble-titles.md) (`style:crayon-and-oil-pastel/crayon-scribble-titles`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Illuminated manuscript and gold leaf](../style/illuminated-manuscript-and-gold-leaf.md) (`style:illuminated-manuscript-and-gold-leaf`) uses this
- [Marginalia creatures](../style/illuminated-manuscript-and-gold-leaf--marginalia-creatures.md) (`style:illuminated-manuscript-and-gold-leaf/marginalia-creatures`) uses this
- [Neon night and light trails](../style/neon-night-and-light-trails.md) (`style:neon-night-and-light-trails`) uses this
- [Light painting](../style/neon-night-and-light-trails--light-painting.md) (`style:neon-night-and-light-trails/light-painting`) uses this
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [SVG 2, the pathLength attribute and stroke dashing](https://www.w3.org/TR/SVG2/paths.html#PathLengthAttribute) · Reviewed 2026-12-14 · svg.strokes writes each stroke with pathLength 1 and animates its dash offset, the standard SVG draw-on technique; ordering, roughening and parsing are Render Box's own plain Python.
  **Limit** · Nearest-end ordering is a greedy guess at a hand's order, not the artist's; arcs are drawn straight and only basic shapes and transforms are read.
