# image.png_shrink

Render Box operation · `op:image.png_shrink`

Makes a PNG smaller without changing one pixel, with oxipng (MIT, through pyoxipng): it tries filters, bit depths, palettes and deflate settings and keeps the smallest file.

- Source: ops.py (OPS['image.png_shrink'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.png_shrink, optimize png, 无损压缩PNG
- 'png' also names, in rank order: `format:png`

## Guidance

Makes a PNG smaller without changing one pixel, with oxipng (MIT, through pyoxipng): it tries filters, bit depths, palettes and deflate settings and keeps the smallest file. Writes out/shrunk.png and out/shrunk.json (the bytes before and after, the saved share, and under_limit against max_bytes when given). The call decodes the source and the result to RGBA and refuses the result unless every value is equal; a result that is not smaller keeps the source's bytes. level 0 to 6 (default 4: slower levels save a little more); strip none, safe (the default: metadata goes, colour chunks stay) or all. Best for sticker, emoji and UI PNGs that must meet a platform's byte limit unchanged. Not for a smaller look with fewer colours: use image.dither or image.palette_lut; not for GIF or video: use media.transcode. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for smaller PNG files with every pixel kept. Not for changing the picture's size: use media.transcode.

## Choice

- Best for: smaller PNG files with every pixel kept
- Not for: changing the picture's size
- Instead: `media.transcode`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per image (estimate)
- Limits: wall 300 s
- Evidence (best_for, row): ops.py OPS['image.png_shrink'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['image.png_shrink'] params and guidance
- Evidence (instead, row): ops.py OPS['media.transcode'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row image.png_shrink: writes out/shrunk.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row image.png_shrink: writes out/shrunk.png
- uses [pyoxipng](../tool/pyoxipng.md) (`tool:pyoxipng`): ops.py row image.png_shrink: its guidance names pyoxipng

## Linked from

- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [pyoxipng](../tool/pyoxipng.md) (`tool:pyoxipng`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Oxipng README](https://github.com/oxipng/oxipng) · Reviewed 2026-12-14 · image.png_shrink: multithreaded lossless PNG and APNG optimiser; MIT
  **Limit** · Lossless only: the saving depends on the picture.
- [Feature-complete APNG optimization](https://github.com/oxipng/oxipng/issues/551) · Reviewed 2026-12-14 · image.png_shrink: APNG files were not supported then
  **Limit** · Lossless only: the saving depends on the picture.
- [Large image error](https://github.com/oxipng/oxipng/issues/326) · Reviewed 2026-12-14 · image.png_shrink: errors on a very large image
  **Limit** · Lossless only: the saving depends on the picture.
