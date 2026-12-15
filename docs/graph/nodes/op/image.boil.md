# image.boil

Render Box operation · `op:image.boil`

Line boil for drawn frames, in numpy on CPU: each frame is redrawn through one of a few wobbled tracings, so a held drawing shimmers the way hand-traced animation does.

- Source: ops.py (OPS['image.boil'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.boil, 线条抖动

## Guidance

Line boil for drawn frames, in numpy on CPU: each frame is redrawn through one of a few wobbled tracings, so a held drawing shimmers the way hand-traced animation does. frames names 1 to 120 pictures of one size, in order; one picture with count gives that many frames of the held drawing (default one full cycle, hold times tracings). hold (default 2) is how many frames a tracing stays, 2 for animation on twos; tracings (default 3) is how many there are before the cycle repeats. strength (default 1.5) is the farthest a point moves, in px: 1 to 2 for clean line art at 1080p, 3 or more reads as shaky. scale (default 24) is the size of a wobble in px: small for jittery pencil, large for a slow swim. The same seed gives the same tracings. Boil lines and flat shapes on a clear or flat ground, before compositing over type or a screen that must stay sharp. Writes out/frames/0001.png and on, and out/boil.json (which tracing each frame shows). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for line boil shimmer on held drawn frames. Not for flicker removal: use video.steady_style.

## Choice

- Best for: line boil shimmer on held drawn frames
- Not for: flicker removal
- Instead: `video.steady_style`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per image (estimate)
- Limits: frames names 1 to 120 pictures of one size, in order; 1 to 2 for clean line art at 1080p, 3 or more reads as shaky; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['image.boil'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one numpy warp a 1080p frame
- Evidence (limits, row): ops.py OPS['image.boil'] params and guidance
- Evidence (instead, row): ops.py OPS['video.steady_style'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row image.boil: its guidance names numpy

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
- [render-pipeline-hand-drawn-2d](../skill/render-pipeline-hand-drawn-2d.md) (`skill:render-pipeline-hand-drawn-2d`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`) uses this
- [Child's drawing](../style/crayon-and-oil-pastel--childs-drawing.md) (`style:crayon-and-oil-pastel/childs-drawing`) uses this
- [Crayon scribble titles](../style/crayon-and-oil-pastel--crayon-scribble-titles.md) (`style:crayon-and-oil-pastel/crayon-scribble-titles`) uses this
- [Kraft-paper crayon](../style/crayon-and-oil-pastel--kraft-paper-crayon.md) (`style:crayon-and-oil-pastel/kraft-paper-crayon`) uses this
- [Oil pastel on dark paper](../style/crayon-and-oil-pastel--oil-pastel-on-dark-paper.md) (`style:crayon-and-oil-pastel/oil-pastel-on-dark-paper`) uses this
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Pillow Image.resize](https://pillow.readthedocs.io/en/stable/reference/Image.html#PIL.Image.Image.resize) · Reviewed 2026-12-14 · image.boil makes each tracing's wobble by enlarging a small seeded random field with Pillow's bicubic resize; the warp that reads each pixel from its moved place is Render Box's own numpy code.
  **Limit** · Resizing a small random field gives a smooth wobble, not a traced drawing: lines keep their weight and only their place changes.
