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

Turns a picture into clean pixel art with @xprite/pixelate (MIT), on CPU. frames names 1 to 120 pictures of one size (PNG, JPEG, WebP, BMP, GIF or TIFF), in order. mode recover (default) is for what an image model drew as pixel art: it finds the grid the model drew on, uneven cells included, and gives the art at 1x, one colour a cell, its stray colours merged. mode convert pixelates any picture at cells columns (default 64; rows by the shape). colors (2 to 256) asks that many colours; palette names the colours to use (#rrggbb each); otherwise recover merges near colours and convert keeps 16. Every frame shares one grid and one palette, so frames of an animation stay steady: recover takes the grid most frames agree on, and refuses the call PIXEL_GRID_UNRELIABLE when no grid has more than half of them, or none is pixel art at all (use convert for those). Writes out/pixel.png for one frame, out/frames/0001.png and on for more, out/preview.png (the first frame scaled up whole, about 512 px a side) and out/pixel.json (the size in cells, the palette, the grid and each frame's own reading). Scale up with image.edit's nearest neighbour; never smooth pixel art. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for clean pixel art from a model's drawing. Not for dithering to a palette: use image.dither.

## Choice

- Best for: clean pixel art from a model's drawing
- Not for: dithering to a palette
- Instead: `image.dither`
- Costs: cpu on cpu, start 45.0 s, 1.4 s per image (estimate)
- Limits: frames names 1 to 120 pictures of one size (PNG, JPEG, WebP, BMP, GIF or TIFF), in order; colors (2 to 256) asks that many colours; recover takes the grid most frames agree on, and refuses the call PIXEL_GRID_UNRELIABLE when no grid has more than half of them, or none is ; wall 900 s
- Evidence (best_for, row): ops.py OPS['image.pixel_clean'] guidance
- Evidence (costs, estimate): estimate from the 10 Dec 2026 bake-off, not a live call: on one Google t2d core worker/pixel_clean.mjs's median was 1.39 s a generated picture, p90 3.7 s
- Evidence (limits, row): ops.py OPS['image.pixel_clean'] params and guidance
- Evidence (instead, row): ops.py OPS['image.dither'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [Super Pyxelate](../repo/sedthh--pyxelate.md) (`repo:sedthh/pyxelate`) uses this
- [render-box-2d-sprite-tileset-and-ui-kit](../skill/render-box-2d-sprite-tileset-and-ui-kit.md) (`skill:render-box-2d-sprite-tileset-and-ui-kit`) uses this
- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-environment-and-diorama](../skill/render-box-environment-and-diorama.md) (`skill:render-box-environment-and-diorama`) uses this
- [render-box-game-trailer-and-store-capsule](../skill/render-box-game-trailer-and-store-capsule.md) (`skill:render-box-game-trailer-and-store-capsule`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-seamless-loop-and-generative-artwork](../skill/render-box-seamless-loop-and-generative-artwork.md) (`skill:render-box-seamless-loop-and-generative-artwork`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-pipeline-game-art](../skill/render-pipeline-game-art.md) (`skill:render-pipeline-game-art`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`) uses this
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Handheld four-shade palette](../style/limited-palette-and-noir--handheld-four-shade-palette.md) (`style:limited-palette-and-noir/handheld-four-shade-palette`) uses this
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`) uses this
- [Pixel art](../style/pixel-art.md) (`style:pixel-art`) uses this
- [16-bit detailed](../style/pixel-art--16-bit-detailed.md) (`style:pixel-art/16-bit-detailed`) uses this
- [3D rendered to pixels](../style/pixel-art--3d-rendered-to-pixels.md) (`style:pixel-art/3d-rendered-to-pixels`) uses this
- [Isometric pixel](../style/pixel-art--isometric-pixel.md) (`style:pixel-art/isometric-pixel`) uses this
- [Pixel scenery loop](../style/pixel-art--pixel-scenery-loop.md) (`style:pixel-art/pixel-scenery-loop`) uses this
- [Retro 80s and 90s broadcast](../style/retro-80s-and-90s-broadcast.md) (`style:retro-80s-and-90s-broadcast`) uses this
- [16-bit console title and attract screen](../style/retro-80s-and-90s-broadcast--16-bit-console-title-and-attract-screen.md) (`style:retro-80s-and-90s-broadcast/16-bit-console-title-and-attract-screen`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Xprite pixel grid recovery and palette snapping](https://github.com/rhinoc/xprite-pixelate) · Reviewed 2026-12-12 · image.pixel_clean uses recover to vote on native grid size across frames or convert to assign cells columns. It snaps the joined frames to a shared palette before splitting them again.
  **Limit** · The worker refuses recovery without a reliable frame and a strict majority on size. Upstream examples give no accuracy guarantee for a sequence.
