# image.dither

Render Box operation · `op:image.dither`

Reduces pictures to a palette with a named dither, in numpy and Pillow on CPU.

- Source: ops.py (OPS['image.dither'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: 1-bit, bayer dither, floyd steinberg, halftone, image.dither, limited palette, 抖动处理
- '1 bit' also names, in rank order: `style:dither-halftone-ascii-and-1-bit`, `style:pixel-art/1-bit-pixel`
- 'bayer dither' also names, in rank order: `style:dither-halftone-ascii-and-1-bit`, `style:dither-halftone-ascii-and-1-bit/ordered-dither-retro-screen`, `method:dither-background`
- 'floyd steinberg' also names, in rank order: `style:dither-halftone-ascii-and-1-bit`, `style:dither-halftone-ascii-and-1-bit/error-diffusion-stills`
- 'halftone' also names, in rank order: `style:dither-halftone-ascii-and-1-bit`, `method:illustration-halftone-line`, `method:turn-an-image-into-shaped-halftone-dots`
- 'limited palette' also names, in rank order: `style:limited-palette-and-noir`

## Guidance

Reduces pictures to a palette with a named dither, in numpy and Pillow on CPU. frames names 1 to 120 pictures of one size (PNG, JPEG, WebP, BMP, GIF or TIFF), in order; palette lists 2 to 64 colours (#rrggbb each; default black and white). method: bayer4 (default), bayer2 and bayer8 are ordered dithers on a 4, 2 or 8 px matrix; halftone is a clustered dot, one round dot every cell px (default 6) whose size is the tone, the print look; floyd_steinberg diffuses each pixel's error to its neighbours, the finest grain on a still; none takes the nearest palette colour and nothing else, for flat posterised colour. The ordered methods and halftone keep their pattern fixed to the pixel grid, so the frames of an animation stay steady; floyd_steinberg shimmers from frame to frame and is refused for more than one frame unless allow_flicker is true. An ordered pixel is a mix of its two nearest palette colours only, so a colour that is on the palette stays flat. strength (0 to 1, default 1) is how much of the pattern is used: at 0 every pixel takes its nearest colour. scale (default 1) shrinks the picture by that whole number first and enlarges it again with nearest neighbour, so each dither dot is scale px wide: on video, use the scale at which the dots survive the encode (3 or more at 1080p). Alpha is kept as on or off at one half. Writes out/dither.png for one frame, out/frames/0001.png and on for more, and out/dither.json (the method, the palette, the colours used). For video, take frames with video.frames and join the results with ffmpeg.run; for pixel art from a generated picture use image.pixel_clean first. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for reducing pictures to a palette with dither. Not for clean pixel art: use image.pixel_clean.

## Choice

- Best for: reducing pictures to a palette with dither
- Not for: clean pixel art
- Instead: `image.pixel_clean`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per image (estimate)
- Limits: frames names 1 to 120 pictures of one size (PNG, JPEG, WebP, BMP, GIF or TIFF), in order; palette lists 2 to 64 colours (#rrggbb each; floyd_steinberg shimmers from frame to frame and is refused for more than one frame unless allow_flicker is true; wall 900 s
- Evidence (best_for, row): ops.py OPS['image.dither'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one numpy nearest-colour pass a 1080p frame
- Evidence (limits, row): ops.py OPS['image.dither'] params and guidance
- Evidence (instead, row): ops.py OPS['image.pixel_clean'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row image.dither: its guidance names numpy
- uses [pillow](../tool/pillow.md) (`tool:pillow`): ops.py row image.dither: its guidance names Pillow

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
- [Brutalist web](../style/brutalist-web.md) (`style:brutalist-web`) uses this
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`) uses this
- [Four-colour newsprint](../style/comic-book-and-ben-day--four-colour-newsprint.md) (`style:comic-book-and-ben-day/four-colour-newsprint`) uses this
- [Pop-art blow-up](../style/comic-book-and-ben-day--pop-art-blow-up.md) (`style:comic-book-and-ben-day/pop-art-blow-up`) uses this
- [Black-and-white screentone](../style/comic-book-and-ben-day--screentone-black-and-white.md) (`style:comic-book-and-ben-day/screentone-black-and-white`) uses this
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Pillow Image.quantize](https://pillow.readthedocs.io/en/stable/reference/Image.html#PIL.Image.Image.quantize) · Reviewed 2026-12-13 · image.dither's floyd_steinberg method is Pillow's quantize against the call's palette. The Bayer and halftone methods are Render Box's own numpy code.
  **Limit** · Error diffusion changes from frame to frame, so the worker refuses it for an animation unless allow_flicker is set. Fine patterns blur under video compression: use scale.
