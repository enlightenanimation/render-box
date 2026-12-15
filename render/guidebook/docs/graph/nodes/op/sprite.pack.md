# sprite.pack

Render Box operation · `op:sprite.pack`

Packs 1 to 512 pictures (PNG, WebP, GIF, BMP or TIFF with alpha; JPEG has none) into one sprite atlas, out/atlas.png, with out/atlas.json, the frame data in the TexturePacker JSON layout that Phaser, PixiJS and Godot importers read:...

- Source: ops.py (OPS['sprite.pack'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: sprite atlas, sprite.pack, spritesheet json, texture packer, 精灵图集

## Guidance

Packs 1 to 512 pictures (PNG, WebP, GIF, BMP or TIFF with alpha; JPEG has none) into one sprite atlas, out/atlas.png, with out/atlas.json, the frame data in the TexturePacker JSON layout that Phaser, PixiJS and Godot importers read: format json_hash (default, frames keyed by name) or json_array. A frame's name is its input's name as given, so walk/0001.png groups an animation; each frame carries frame, trimmed, spriteSourceSize and sourceSize, never rotated. trim (default true) cuts each picture to its opaque box and records the offset: turn it off for tiles, which must keep their size. Pictures whose pixels are identical share one place. extrude (default 1) repeats each picture's edge that many pixels outward so a sprite never shows its neighbour's colour at its border, and padding (default 1) leaves clear pixels after that. The atlas is one page, as small as shelves of the pictures allow up to max_size (default 2048) a side; power_of_two rounds each side up. Pictures that do not fit one page fail the call, saying the size they need. Every frame is read back out of the finished atlas and compared with its picture before anything is written; out/pack.json gives the size, the share filled and how many frames share a place. Pixel art goes through image.pixel_clean first, at 1x. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for packed sprite atlases with TexturePacker JSON. Not for equal-cell flipbooks: use sprite.flipbook.

## Choice

- Best for: packed sprite atlases with TexturePacker JSON
- Not for: equal-cell flipbooks
- Instead: `sprite.flipbook`
- Costs: cpu on cpu, start 45.0 s, 0.02 s per image (estimate)
- Limits: Packs 1 to 512 pictures (PNG, WebP, GIF, BMP or TIFF with alpha; The atlas is one page, as small as shelves of the pictures allow up to max_size (default 2048) a side; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['sprite.pack'] guidance
- Evidence (costs, estimate): design estimate, not a live call: Pillow decodes, trims and pastes each picture
- Evidence (limits, row): ops.py OPS['sprite.pack'] params and guidance
- Evidence (instead, row): ops.py OPS['sprite.flipbook'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row sprite.pack: writes out/atlas.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row sprite.pack: writes out/atlas.png
- uses [godot](../tool/godot.md) (`tool:godot`): ops.py row sprite.pack: its guidance names godot

## Linked from

- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-interactive-piece](../skill/render-box-interactive-piece.md) (`skill:render-box-interactive-piece`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-pipeline-game-art](../skill/render-pipeline-game-art.md) (`skill:render-pipeline-game-art`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [TexturePacker documentation](https://www.codeandweb.com/texturepacker/documentation) · Reviewed 2026-12-13 · sprite.pack writes the TexturePacker JSON hash or array layout (frame, trimmed, spriteSourceSize, sourceSize) that Phaser, PixiJS and Godot importers read.
  **Limit** · The packer is Render Box's own shelf packer in Pillow: one page, no rotation, no polygon trim. Check the atlas in the target engine's own loader.
