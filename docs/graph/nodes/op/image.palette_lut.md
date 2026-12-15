# image.palette_lut

Render Box operation · `op:image.palette_lut`

Builds one LUT that maps any picture onto a palette, so every shot of a film can be locked to the same colours, in numpy on CPU with no trained weights.

- Source: ops.py (OPS['image.palette_lut'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.palette_lut, lock to a palette, palette lut, 调色板查找表

## Guidance

Builds one LUT that maps any picture onto a palette, so every shot of a film can be locked to the same colours, in numpy on CPU with no trained weights. palette lists 2 to 64 colours (#rrggbb each), or reference names a picture to take colors of them from (default 8, by median cut). mode smooth (default) mixes the nearest palette colours in Oklab, so gradients stay gradients and a colour already on the palette keeps itself; softness (default 1) widens or narrows the mix. mode nearest gives every colour its one nearest palette colour: flat posterised colour for pixel art, and banding on photographs; read such a cube with nearest interpolation (lut3d interp=nearest, as apply does), or every step gains in-between colours. preserve_luma (0 to 1, default 0) moves lightness back toward the input's, which keeps shading readable and takes colours off the palette. Writes out/palette.cube (size 33 by default, or 17 or 65; for FFmpeg lut3d, DaVinci Resolve or any editor), out/swatch.png (hue and grey ramps before and after, over the palette's chips, to look at) and out/lut.json: the palette, grey_order_kept (false means a darker grey came out lighter than a lighter one: reorder or add a neutral), and the palette colours no input reaches. apply names a picture (out/applied.png, with the share of its pixels on the palette and each colour's use) or a clip (out/applied.mp4, sound copied, not measured). A LUT cannot dither: run image.dither after it for patterned tone. Quantise last, after blur and anti-aliasing. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for one LUT locking every shot to a palette. Not for checking pixel frames: use image.palette_lock.

## Choice

- Best for: one LUT locking every shot to a palette
- Not for: checking pixel frames
- Instead: `image.palette_lock`
- Costs: cpu on cpu, start 45.0 s, 3 s per call (estimate)
- Limits: palette lists 2 to 64 colours (#rrggbb each), or reference names a picture to take colors of them from (default 8, by median cut); each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['image.palette_lut'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one numpy pass over a 33-point lattice, a swatch, and one picture; a clip adds an FFmpeg lut3d encode at about real time at 10
- Evidence (limits, row): ops.py OPS['image.palette_lut'] params and guidance
- Evidence (instead, row): ops.py OPS['image.palette_lock'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row image.palette_lut: its guidance names ffmpeg
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row image.palette_lut: its guidance names numpy

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [Art Nouveau and Deco poster](../style/art-nouveau-and-deco-poster.md) (`style:art-nouveau-and-deco-poster`) uses this
- [National park screen print](../style/art-nouveau-and-deco-poster--national-park-screen-print.md) (`style:art-nouveau-and-deco-poster/national-park-screen-print`) uses this
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`) uses this
- [Illuminated manuscript and gold leaf](../style/illuminated-manuscript-and-gold-leaf.md) (`style:illuminated-manuscript-and-gold-leaf`) uses this
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`) uses this
- [Stained glass and mosaic](../style/stained-glass-and-mosaic.md) (`style:stained-glass-and-mosaic`) uses this
- [Opalescent lamp glass](../style/stained-glass-and-mosaic--opalescent-lamp-glass.md) (`style:stained-glass-and-mosaic/opalescent-lamp-glass`) uses this
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`) uses this
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`) uses this
- [Shin-hanga twilight](../style/ukiyo-e-and-japanese-woodblock--shin-hanga-twilight.md) (`style:ukiyo-e-and-japanese-woodblock/shin-hanga-twilight`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg lut3d filter](https://ffmpeg.org/ffmpeg-filters.html#lut3d) · Reviewed 2026-12-13 · image.palette_lut writes a .cube that lut3d and editors read, and applies it to a clip with tetrahedral interpolation, or nearest for a hard-step palette.
  **Limit** · A 3D LUT maps each colour alone: it cannot dither or see neighbours, and a cube of hard palette steps gains in-between colours when read with interpolation.
