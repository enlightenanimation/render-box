# image.print_export

Render Box operation · `op:image.print_export`

Writes a still at 16 bits a channel for print, with an optional grade applied in float first.

- Source: ops.py (OPS['image.print_export'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.print_export, 印刷级导出

## Guidance

Writes a still at 16 bits a channel for print, with an optional grade applied in float first. image is the picture; lut names a 3D .cube (video.grade's, image.film_look's, image.palette_lut's or color.ocio_lut's), read with trilinear interpolation before the one rounding to 16 bits, so a grade that squeezes the range keeps every step of the source where an 8-bit file would band. format tiff (default) writes out/print.tif, an uncompressed baseline TIFF; png writes out/print.png. dpi (default 300) is stored in the file. out/print.json gives the size in px and in mm at that dpi, levels_in, levels_out and levels_at_8_bits per channel (distinct values: out against 8 bits is what the 16 bits saved) and the file's SHA-256. A 16-bit greyscale source keeps its 16 bits; any other source is read at 8 bits a channel and its alpha is dropped. output_profile names an ICC profile (an RGB or CMYK printer profile, .icc or .icm) to convert to through LittleCMS (Pillow's ImageCms): from source_profile, else the picture's embedded profile, else built-in sRGB; intent perceptual (default), relative, saturation or absolute; black_point (default true) is black point compensation. The output profile is embedded in the file; a CMYK profile writes a four-channel TIFF and refuses png. print.json's colour names the profiles and intent and gives out_of_gamut_share (pixels whose round trip moves more than 3 delta E). No profile is bundled: pass one. Without output_profile nothing is converted or embedded. Up to 36 megapixels. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for 16-bit print stills with a float grade. Not for screen video: use video.grade.

## Choice

- Best for: 16-bit print stills with a float grade
- Not for: screen video
- Instead: `video.grade`
- Costs: cpu on cpu, start 45.0 s, 4 s per call (estimate)
- Limits: a CMYK profile writes a four-channel TIFF and refuses png; Up to 36 megapixels; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['image.print_export'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one numpy pass over a picture and one file written
- Evidence (limits, row): ops.py OPS['image.print_export'] params and guidance
- Evidence (instead, row): ops.py OPS['video.grade'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [pillow](../tool/pillow.md) (`tool:pillow`): ops.py row image.print_export: its guidance names Pillow

## Linked from

- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-print-editorial](../skill/render-pipeline-print-editorial.md) (`skill:render-pipeline-print-editorial`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [PNG specification (W3C), 16-bit truecolour and pHYs](https://www.w3.org/TR/png-3/) · Reviewed 2026-12-13 · image.print_export writes its PNG by this layout in its own code, and its TIFF as an uncompressed baseline file.
  **Limit** · A source other than 16-bit greyscale is read at 8 bits a channel.
- [FFmpeg lut3d filter](https://ffmpeg.org/ffmpeg-filters.html#lut3d) · Reviewed 2026-12-13 · The .cube layout image.print_export reads is the one lut3d and video.grade use.
  **Limit** · A .cube carries colour only; the op reads 3D cubes of up to 129 points a side.
- [Little CMS 2 (LittleCMS), MIT, through Pillow's ImageCms](https://www.littlecms.com/) · Reviewed 2026-12-14 · image.print_export converts between ICC profiles with LittleCMS's rendering intents and black point compensation, and measures out of gamut by a round trip in Lab.
  **Limit** · Pillow's ImageCms converts 8 bits a channel, so the op samples the transform on a 52-point lattice and interpolates in float; no ICC profile is bundled.
