# image.cutout

Render Box operation · `op:image.cutout`

A simple cut-out: the image with a mask (white keeps) as its alpha, feathered by a blur radius in pixels, to out/cutout.png.

- Source: ops.py (OPS['image.cutout'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: alpha cutout, apply a mask, image.cutout, 透明抠图

## Guidance

A simple cut-out: the image with a mask (white keeps) as its alpha, feathered by a blur radius in pixels, to out/cutout.png. Masks come from image.remove_background or image.segment. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for applying a mask you already have as alpha. Not for finding the mask: use image.remove_background.

## Choice

- Best for: applying a mask you already have as alpha
- Not for: finding the mask
- Instead: `image.remove_background`
- Costs: cpu on cpu, start 45.0 s, 1 s per image (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['image.cutout'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['image.cutout'] params and guidance
- Evidence (instead, row): ops.py OPS['image.remove_background'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-product-ad](../skill/render-box-product-ad.md) (`skill:render-box-product-ad`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`) uses this
- [High-key studio white](../style/high-key-studio-white.md) (`style:high-key-studio-white`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Pillow channel multiplication](https://pillow.readthedocs.io/en/stable/reference/ImageChops.html) · Reviewed 2026-12-12 · image.cutout reads a supplied mask as grayscale, resizes it to the image if needed and applies optional invert and feather before multiplying by the existing alpha channel.
  **Limit** · Multiplication cannot recover previously transparent pixels. This operation requires the caller to supply the mask.
