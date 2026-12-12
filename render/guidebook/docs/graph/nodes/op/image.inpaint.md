# image.inpaint

Render Box operation · `op:image.inpaint`

Removes what a mask marks from a picture and fills the hole with LaMa (Apache-2.0), on CPU.

- Source: ops.py (OPS['image.inpaint'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: fill missing pixels, image.inpaint, object removal, 图像修复

## Guidance

Removes what a mask marks from a picture and fills the hole with LaMa (Apache-2.0), on CPU. mask is the picture's size, white on what to remove (image.segment makes one); it is grown by grow pixels (default 4). Writes out/filled.png, every pixel outside the grown mask unchanged, and out/report.json. The model draws 512 pixels across the hole's surroundings: a hole over about 250 pixels wide is drawn smaller and enlarged, so it looks soft. The fill is invented. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Linked from

- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
