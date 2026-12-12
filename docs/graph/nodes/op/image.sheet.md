# image.sheet

Render Box operation · `op:image.sheet`

Lays 1 to 64 pictures (PNG, JPEG, WebP, BMP, GIF or TIFF inputs named in images, in that order) side by side as one sheet for an agent or a person to look at, to out/sheet.png (or .jpg) and out/sheet.json.

- Source: ops.py (OPS['image.sheet'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: contact sheet, image.sheet, thumbnail grid, 缩略图集
- 'contact sheet' also names, in rank order: `verifier:animation-contact-hook-phone-sheet-qa`, `method:cut-a-mod-showcase-video-from-contact-sheets`, `method:read-a-screen-capture-through-its-contact-sheet-and-transcript`

## Guidance

Lays 1 to 64 pictures (PNG, JPEG, WebP, BMP, GIF or TIFF inputs named in images, in that order) side by side as one sheet for an agent or a person to look at, to out/sheet.png (or .jpg) and out/sheet.json. Every cell has the same box: cell px wide (default 256) and as tall as the tallest picture's shape; each picture is fitted whole and centred, never cropped or stretched, with a thin grey edge. labels, one per picture, are drawn under the cells on two lines, the first filled before the second, in DejaVu Sans Bold, or in Noto Sans CJK Bold for every label once any has Chinese, Japanese or Korean. Before the run each label is laid out as it will be drawn, from tables of the two fonts' advance widths: one that cannot fit its two lines whole is refused, saying how many characters to cut, and so is one with an emoji. At cell 256 two lines hold about 67 characters of lowercase text (81 in the CJK font) or 38 Chinese, Japanese or Korean; at 64, 22 (27) or 12. A character beyond Latin, Latin-1, Latin Extended-A, common punctuation and CJK counts as the widest glyph, so a label with one can be refused though it would fit. Kerning, which the tables leave out, can widen a line by a pixel or two: a label that close to the edge can still be cut with an ellipsis, and out/sheet.json marks it label_cut true. columns defaults to min(8, pictures). mode pairs takes an even count in (before, after) order and keeps each pair on one row: columns must be even and defaults to 4 (two pairs a row), with a wider gap between pairs and between rows. A sheet wider than 4096 px is refused before it runs; one taller fails by name. out/sheet.json gives the sheet's size and each cell's box and picture box by its input and label. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Linked from

- [Grade agent-built effects from filmstrips with a second agent](../method/grade-agent-built-vfx-from-filmstrips.md) (`method:grade-agent-built-vfx-from-filmstrips`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Pillow font advances and kerning](https://pillow.readthedocs.io/en/stable/reference/ImageFont.html) · Reviewed 2026-12-12 · image.sheet fits 1 to 64 ordered images into cells. Label wrapping uses the larger of tabulated widths and getlength measurements, with two lines per label and label_cut in sheet.json.
  **Limit** · Pairs need even counts and even columns. A borderline label can still be truncated because kerning changes advance width.
