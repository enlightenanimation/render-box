# image.pixel_clean

Render Box operation · `op:image.pixel_clean`

Turns a picture into clean pixel art with @xprite/pixelate (MIT), on CPU.

- Source: ops.py (OPS['image.pixel_clean'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: clean pixel art, image.pixel_clean, pixel grid cleanup, 像素画清理
- 'clean pixel art' also names, in rank order: `method:recover-the-native-grid-of-generated-pixel-art`

## Guidance

Turns a picture into clean pixel art with @xprite/pixelate (MIT), on CPU. frames names 1 to 120 pictures of one size (PNG, JPEG, WebP, BMP, GIF or TIFF), in order. mode recover (default) is for what an image model drew as pixel art: it finds the grid the model drew on, uneven cells included, and gives the art at 1x, one colour a cell, its stray colours merged. mode convert pixelates any picture at cells columns (default 64; rows by the shape). colors (2 to 256) asks that many colours; palette names the colours to use (#rrggbb each); otherwise recover merges near colours and convert keeps 16. Every frame shares one grid and one palette, so frames of an animation stay steady: recover takes the grid most frames agree on, and refuses the call PIXEL_GRID_UNRELIABLE when no grid has more than half of them, or none is pixel art at all (use convert for those). Writes out/pixel.png for one frame, out/frames/0001.png and on for more, out/preview.png (the first frame scaled up whole, about 512 px a side) and out/pixel.json (the size in cells, the palette, the grid and each frame's own reading). Scale up with image.edit's nearest neighbour; never smooth pixel art. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. File in, file out, with no recipe in a world: a kept output is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Linked from

- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Xprite pixel grid recovery and palette snapping](https://github.com/rhinoc/xprite-pixelate) · Reviewed 2026-12-12 · image.pixel_clean uses recover to vote on native grid size across frames or convert to assign cells columns. It snaps the joined frames to a shared palette before splitting them again.
  **Limit** · The worker refuses recovery without a reliable frame and a strict majority on size. Upstream examples give no accuracy guarantee for a sequence.
