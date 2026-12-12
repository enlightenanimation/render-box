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

A simple cut-out: the image with a mask (white keeps) as its alpha, feathered by a blur radius in pixels, to out/cutout.png. Masks come from image.remove_background or image.segment. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Linked from

- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Pillow channel multiplication](https://pillow.readthedocs.io/en/stable/reference/ImageChops.html) · Reviewed 2026-12-12 · image.cutout reads a supplied mask as grayscale, resizes it to the image if needed and applies optional invert and feather before multiplying by the existing alpha channel.
  **Limit** · Multiplication cannot recover previously transparent pixels. This operation requires the caller to supply the mask.
