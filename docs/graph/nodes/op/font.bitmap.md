# font.bitmap

Render Box operation · `op:font.bitmap`

A bitmap font from a TrueType or OpenType font, in the AngelCode BMFont text layout that Godot, Phaser, PixiJS, libGDX and Unity's TextMesh importers read: out/font.fnt beside one page, out/font.png (white glyphs, coverage in alpha).

- Source: ops.py (OPS['font.bitmap'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: font.bitmap, 像素位图字体制作

## Guidance

A bitmap font from a TrueType or OpenType font, in the AngelCode BMFont text layout that Godot, Phaser, PixiJS, libGDX and Unity's TextMesh importers read: out/font.fnt beside one page, out/font.png (white glyphs, coverage in alpha). font is the .ttf, .otf or .ttc; size the pixel size (default 32); chars lists strings whose characters the font carries (default printable ASCII). Each glyph is drawn by FreeType at that size, laid on shelves of a power-of-two page up to max_size (default 2048), and read back out of the finished page before anything is written. A character the font has no glyph for is listed in out/font.json's missing and left out, never written as the font's box. kerning (default true) writes the pairs FreeType's advance gives among the first 128 characters. Pixel fonts keep their grid at a size that is a whole multiple of their design size. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for BMFont bitmap fonts for game engines. Not for sprite atlases: use sprite.pack.

## Choice

- Best for: BMFont bitmap fonts for game engines
- Not for: sprite atlases
- Instead: `sprite.pack`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per call (estimate)
- Limits: Each glyph is drawn by FreeType at that size, laid on shelves of a power-of-two page up to max_size (default 2048), and read back out of the; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['font.bitmap'] guidance
- Evidence (costs, estimate): design estimate, not a live call: FreeType draws each glyph through Pillow
- Evidence (limits, row): ops.py OPS['font.bitmap'] params and guidance
- Evidence (instead, row): ops.py OPS['sprite.pack'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row font.bitmap: writes out/font.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row font.bitmap: writes out/font.png
- uses [godot](../tool/godot.md) (`tool:godot`): ops.py row font.bitmap: its guidance names godot

## Linked from

- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-pipeline-game-art](../skill/render-pipeline-game-art.md) (`skill:render-pipeline-game-art`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [AngelCode BMFont file format](https://www.angelcode.com/products/bmfont/doc/file_format.html) · Reviewed 2026-12-14 · font.bitmap writes the BMFont text layout (info, common, page, char and kerning lines) that game engines' bitmap-font importers read.
  **Limit** · One page, no channel packing, no signed-distance field: a font that must scale needs a size per use.
