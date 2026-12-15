# font.msdf

Render Box operation · `op:font.msdf`

A distance-field font from a TrueType or OpenType font with msdfgen (MIT): each glyph is a multi-channel signed distance field, so a shader draws its edges and corners sharp at any scale from one small page.

- Source: ops.py (OPS['font.msdf'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: MSDF font atlas, font.msdf, multi-channel signed distance field font, 多通道距离场字体图集

## Guidance

A distance-field font from a TrueType or OpenType font with msdfgen (MIT): each glyph is a multi-channel signed distance field, so a shader draws its edges and corners sharp at any scale from one small page. Writes out/font.png (the fields on one power-of-two page), out/font.fnt in the AngelCode BMFont text layout with its distanceField line (fieldType, distanceRange), which PixiJS's and three-bmfont-text's MSDF loaders read, and out/font.json. font is the .ttf, .otf or .ttc (face 0); size the pixels per em of the field (default 32; 24 to 48 covers most titles); chars lists strings whose characters the font carries (default printable ASCII); pxrange the field's width in pixels (default 4; the shader's screen range must stay at or above 1, so a field drawn smaller than about a quarter of its size breaks up); field msdf (RGB) or mtsdf (RGB plus a true distance in alpha, for outlines, glows and shadows). Every glyph is drawn back from its own field at four times its size and compared with FreeType's drawing at that size: out/font.json gives each glyph's overlap (intersection over union), the lowest and the mean, and a glyph below 0.75 fails the call. A character the font lacks is listed as missing and left out. No kerning pairs are written. Best for titles, logos set in a font, and web or game text that scales or moves in a shader. Not for plain pixel text at one size: use font.bitmap; not for laying out or animating outlines in a page: use the vendored opentype.js. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for type that stays sharp when a shader scales it far. Not for small pixel-art lettering: use font.bitmap.

## Choice

- Best for: type that stays sharp when a shader scales it far
- Not for: small pixel-art lettering
- Instead: `font.bitmap`
- Costs: cpu on cpu, start 45.0 s, 1.0 s per call (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['font.msdf'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['font.msdf'] params and guidance
- Evidence (instead, row): ops.py OPS['font.bitmap'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row font.msdf: writes out/font.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row font.msdf: writes out/font.png
- uses [msdfgen](../tool/msdfgen.md) (`tool:msdfgen`): ops.py row font.msdf: its guidance names msdfgen
- uses [opentype.js](../tool/opentype-js.md) (`tool:opentype-js`): ops.py row font.msdf: its guidance names opentype.js

## Linked from

- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [msdfgen](../tool/msdfgen.md) (`tool:msdfgen`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [msdfgen README](https://github.com/Chlumsky/msdfgen) · Reviewed 2026-12-14 · font.msdf: multi-channel distance fields reproduce sharp corners; MIT
  **Limit** · The shader's screen pixel range must stay at or above 1, so very small text breaks up.
- [fwidth(sigDist) is the wrong AA measure](https://github.com/Chlumsky/msdfgen/issues/36) · Reviewed 2026-12-14 · font.msdf: users' ugly small text; the author agrees the example shader measure is wrong
  **Limit** · The shader's screen pixel range must stay at or above 1, so very small text breaks up.
- [Improved anti-aliasing](https://github.com/Chlumsky/msdfgen/issues/22) · Reviewed 2026-12-14 · font.msdf: a user's shader with median of channels and derivative based smoothing
  **Limit** · The shader's screen pixel range must stay at or above 1, so very small text breaks up.
