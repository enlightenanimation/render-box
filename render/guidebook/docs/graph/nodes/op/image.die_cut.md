# image.die_cut

Render Box operation · `op:image.die_cut`

Gives a sticker its die-cut rim and cut line and writes it under a platform's size and byte limits, in our own numpy and Pillow code with no weights.

- Source: ops.py (OPS['image.die_cut'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: image.die_cut, sticker die cut, sticker file size limit, white sticker border, 贴纸模切白边

## Guidance

Gives a sticker its die-cut rim and cut line and writes it under a platform's size and byte limits, in our own numpy and Pillow code with no weights. image is one cut-out on a transparent ground (an opaque picture is refused: cut it out first with image.cutout); frames (2 to 90, in order) instead writes one looping animated WebP at fps (default 15). The subject's alpha is grown by a disc of rim px at the output size (default 12), so the border is the same width all round with round corners, painted rim_colour (white default, black) under the subject, with an optional soft drop shadow; an animation's rim grows from the union of all its frames, so the outline holds still. out/cut.svg is the outer edge of each piece of the rim as a closed path in the output's pixels: the die line for a printed sheet. platform telegram (one side exactly 512 px, the other at most 512, PNG or WebP, at most 512 KB; static only, since its animated stickers are WEBM or TGS), whatsapp (512x512 WebP, at most 100 KB static or 500 KB animated, the subject kept 16 px inside the edge) or custom with size (the longest side) and max_kb. The file is written lossless first; over the limit a PNG is reduced to 256 colours and a WebP steps its quality down from 95 to 40. out/die_cut.json gives the size, bytes, limit, the setting that fitted, the rim width, the subject's box, the pieces of the rim (a die cut wants one) and fits; a file still over the limit, a rim in two pieces or a subject in the margin is written and named in problems, never hidden. Best for messaging stickers and the die line of a sticker sheet. Not for a whole sheet of stickers to print: lay them out with image.print_sheet; not for a video sticker: use media.transcode. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for sticker die-cut rims and cut lines within platform limits. Not for cutting a subject out of a still: use image.remove_background.

## Choice

- Best for: sticker die-cut rims and cut lines within platform limits
- Not for: cutting a subject out of a still
- Instead: `image.remove_background`
- Costs: cpu on cpu, start 45.0 s, 1 s per image (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['image.die_cut'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['image.die_cut'] params and guidance
- Evidence (instead, row): ops.py OPS['image.remove_background'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row image.die_cut: writes out/die_cut.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row image.die_cut: writes out/sticker.png
- uses [SVG](../format/svg.md) (`format:svg`): ops.py row image.die_cut: writes out/cut.svg
- uses [WebP](../format/webp.md) (`format:webp`): ops.py row image.die_cut: writes out/sticker.webp
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row image.die_cut: its guidance names numpy
- uses [pillow](../tool/pillow.md) (`tool:pillow`): ops.py row image.die_cut: its guidance names Pillow

## Linked from

- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Telegram: Stickers](https://core.telegram.org/stickers) · Reviewed 2026-12-14 · image.die_cut's telegram platform keeps one side at 512 px, PNG or WebP, as this page states for static stickers.
  **Limit** · Telegram's own page; limits can change, and its animated stickers (WEBM, TGS) are outside this operation.
- [Vonage: Using WhatsApp Stickers with the Messages API](https://developer.vonage.com/messages/guides/whatsapp-stickers) · Reviewed 2026-12-14 · image.die_cut's whatsapp platform uses this page's 512x512 WebP, 100 KB static and 500 KB animated limits.
  **Limit** · A messaging vendor's guide, not Meta's own documentation; another vendor's page disagrees on animated stickers.
