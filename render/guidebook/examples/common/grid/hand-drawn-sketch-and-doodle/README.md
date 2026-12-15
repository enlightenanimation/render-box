# Worked source: Hand-drawn sketch and doodle, first test

Written, not run.

## What runs it
Two `web.snapshot` calls at 512 by 512, one for `index.html` and one for `clean.html`. I did not read
`web.snapshot`'s parameter row: take the names from `render_ops {op: "web.snapshot"}` before running.

## What the files do
- `index.html`: an SVG cube whose twelve edges are polylines. Each point strays up to 1.5 px from the true line, each
  stroke overshoots its corners slightly and has its own width (3 px, varying 40 %). A seeded generator supplies
  every random value, so the drawing repeats exactly. The word TEST is real text in a real font.
- `clean.html`: the same cube with straight lines.

## What the three checks measure
1. `measure.layout` on the page's SVG with `expect: ["TEST"]`, `min_contrast: 4.5`: the text is present, inside the
   frame and readable. The page builds its strokes by script, so pass the SVG as the browser serialises it, or a
   static copy with the same text element.
2. `measure.visual` with `expect: "changed"`, `min_changed: 0.01`: the wobble is visible against the clean drawing.
3. `measure.replay` in `tolerance` mode, `tolerance: 0.01`: a second capture gives the same picture (browsers are
   compared by tolerance, not by hash).

## Marked unverified
Which fonts the capture machine carries. If "DejaVu Sans" is absent, send a font file with the page and name it in
`@font-face`.

## Round-seven correction (parameter rows read 13 Dec)
- `web.snapshot` takes one parameter, `at` (seconds, default 0), and writes `out/frame.png` of a page with a registered timeline; it has no width or height. The frame size comes from the page's own composition, so `index.html` must be laid out as a HyperFrames page (see the `hyperframes` skill for the page contract; not read by this thread). Send both pages as one call with items.
- A route with every name confirmed: build the wobbly SVG in `sandbox.run` (the same seeded code, run under node, writing `out/sketch.svg`), then `svg.render` with `svg`, `width: 512`, `height: 512`, `format: "png"`; it writes `out/image.png` with resvg. This also gives `measure.layout` a static SVG to read.
