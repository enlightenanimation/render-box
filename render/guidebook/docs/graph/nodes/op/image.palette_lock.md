# image.palette_lock

Render Box operation · `op:image.palette_lock`

Checks that every frame of a pixel animation keeps to one palette, and snaps the frames onto it when asked.

- Source: ops.py (OPS['image.palette_lock'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.palette_lock, 像素调色板锁定

## Guidance

Checks that every frame of a pixel animation keeps to one palette, and snaps the frames onto it when asked. frames lists 1 to 240 pictures; palette lists up to 64 colours (#rrggbb each), or is left out, and then the palette is the first frame's own colours. out/palette_lock.json gives, for each frame, its opaque pixels, how many are off the palette and the eight commonest stray colours, and the palette colours no frame uses; locked fails when any pixel strays. outline lists the one outline colour: each frame's outline_share is the share of its silhouette edge that carries it, and outline fails when two frames differ by more than 0.1, which shows a frame that lost its outline. fix true writes out/frames/0001.png and on, each stray pixel moved to its nearest palette colour; alpha is kept. To put a whole film on a palette use image.palette_lut; for pixel art from a generated picture use image.pixel_clean first. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for checking pixel animation frames keep one palette. Not for building a LUT for footage: use image.palette_lut.

## Choice

- Best for: checking pixel animation frames keep one palette
- Not for: building a LUT for footage
- Instead: `image.palette_lut`
- Costs: cpu on cpu, start 45.0 s, 3 s per call (estimate)
- Limits: frames lists 1 to 240 pictures; palette lists up to 64 colours (#rrggbb each), or is left out, and then the palette is the first frame's own colours; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['image.palette_lock'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one numpy pass over each frame
- Evidence (limits, row): ops.py OPS['image.palette_lock'] params and guidance
- Evidence (instead, row): ops.py OPS['image.palette_lut'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-2d-sprite-tileset-and-ui-kit](../skill/render-box-2d-sprite-tileset-and-ui-kit.md) (`skill:render-box-2d-sprite-tileset-and-ui-kit`) uses this
- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-pipeline-game-art](../skill/render-pipeline-game-art.md) (`skill:render-pipeline-game-art`) uses this
- [render-pipeline-hand-drawn-2d](../skill/render-pipeline-hand-drawn-2d.md) (`skill:render-pipeline-hand-drawn-2d`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [Art deco](../style/art-deco.md) (`style:art-deco`) uses this
- [Art Nouveau and Deco poster](../style/art-nouveau-and-deco-poster.md) (`style:art-nouveau-and-deco-poster`) uses this
- [Bauhaus geometric](../style/bauhaus-geometric.md) (`style:bauhaus-geometric`) uses this
- [Bauhaus poster](../style/bauhaus-geometric--bauhaus-poster.md) (`style:bauhaus-geometric/bauhaus-poster`) uses this
- [Neoplastic grid](../style/bauhaus-geometric--neoplastic-grid.md) (`style:bauhaus-geometric/neoplastic-grid`) uses this
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`) uses this
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`) uses this
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`) uses this
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`) uses this
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Pixel art](../style/pixel-art.md) (`style:pixel-art`) uses this
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`) uses this
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Pillow Image module](https://pillow.readthedocs.io/en/stable/reference/Image.html) · Reviewed 2026-12-13 · image.palette_lock reads each frame's pixels with Pillow, counts those off the palette and snaps them to the nearest palette colour when asked.
  **Limit** · Nearest colour is measured in RGB, which is not how the eye ranks closeness. Snapping can change a shade a person chose; the report says how many pixels moved.
