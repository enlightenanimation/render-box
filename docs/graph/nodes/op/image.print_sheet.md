# image.print_sheet

Render Box operation · `op:image.print_sheet`

Imposes card faces on press sheets with their bleed and crop marks, the print step of a card deck.

- Source: ops.py (OPS['image.print_sheet'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: card imposition, image.print_sheet, print sheet with crop marks, 拼版裁切线印刷版

## Guidance

Imposes card faces on press sheets with their bleed and crop marks, the print step of a card deck. images names 1 to 144 faces in deck order (PNG, JPEG, WebP or TIFF); card_mm is the trim size [width, height] in mm (default [63, 88], poker; [70, 120] tarot) and bleed_mm the art beyond the trim on each side (default 3). A face shaped like trim plus bleed is placed as it is; one shaped like the trim alone gets its bleed by mirroring its outer strip (the report says mirrored); any other shape is refused. sheet is a4 (default), letter, a3, sra3 or tabloid, or sheet_mm any [width, height]; the grid holds as many cards as fit, on whichever orientation holds more, gutter_mm apart (default twice the bleed; 0 butts the cards so neighbours share each cut, nine poker cards on A4), centred. Crop marks sit on every trim line outside the grid: each starts mark_offset_mm (default 3, never less than the bleed, so no mark prints on art) beyond the grid's outer trim edge and runs mark_length_mm (default 5) outward, mark_weight_pt (default 0.25) wide, black (all inks on a CMYK page). back names one card back: after each face sheet comes a back sheet with its columns mirrored, for printing both sides and flipping on the long edge. Writes out/sheets.pdf (every page at dpi, default 300), out/pages/sheet-01.png and on, one a page (TIFF when every input is CMYK), and out/sheets.json: sheet and card sizes in mm and px, columns, rows, cards a sheet, every card's trim box in mm and every mark as a segment in mm from the sheet's top left. Up to 16 pages a call. Best for the press or print-and-play sheets of cards, tiles or tokens of one size. Not for a contact sheet to look at: use image.sheet; not for colour conversion: send a page to image.print_export. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for card faces imposed on press sheets with bleed and crop marks. Not for packed sprite atlases: use sprite.pack.

## Choice

- Best for: card faces imposed on press sheets with bleed and crop marks
- Not for: packed sprite atlases
- Instead: `sprite.pack`
- Costs: cpu on cpu, start 45.0 s, 1 s per image (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['image.print_sheet'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['image.print_sheet'] params and guidance
- Evidence (instead, row): ops.py OPS['sprite.pack'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row image.print_sheet: writes out/sheets.json
- uses [PDF](../format/pdf.md) (`format:pdf`): ops.py row image.print_sheet: writes out/sheets.pdf

## Linked from

- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Wikipedia: Crop marks](https://en.wikipedia.org/wiki/Crop_marks) · Reviewed 2026-12-14 · image.print_sheet draws its marks outside the trim and the bleed, as this page describes trim marks.
  **Limit** · A general description of trim and crop marks; the offset and length are the operation's own defaults, stated as defaults.
