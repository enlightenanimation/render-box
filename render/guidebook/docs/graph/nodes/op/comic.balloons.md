# comic.balloons

Render Box operation · `op:comic.balloons`

Places speech balloons on a comic page or a webtoon strip, points each tail at its speaker and checks the reading order, in our own Python with Pillow and no weights.

- Source: ops.py (OPS['comic.balloons'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: balloon tails, comic reading order, comic.balloons, speech balloon placement, 漫画对白气泡与阅读顺序

## Guidance

Places speech balloons on a comic page or a webtoon strip, points each tail at its speaker and checks the reading order, in our own Python with Pillow and no weights. layout is a JSON file: page {width, height} in px, panels (id and box [x0, y0, x1, y1]), lines in script order (panel, text, kind speech, thought, shout or caption, and for all but captions speaker, the [x, y] of the speaker's mouth), and optional keep_out boxes (faces, hands) no balloon may cover. direction is ltr (default), rtl (manga) or vertical (a webtoon strip). Panels are read in rows top to bottom, each row along the direction (vertical: by top edge); the panel order is reported, and a script that visits panels in another order is named. Each line is wrapped so its balloon is about 1.6 times as wide as tall at font_px (default 32, in the font given, else DejaVu Sans) and placed by searching positions in its panel: inside it, covering no speaker, keep_out box or other balloon, read after the panel's previous balloon (lower, or level and further along), then as high and as near its speaker as it can be; a caption sits in the panel's first corner. A tail is a narrow triangle that stops tail_gap px (default 24) short of the speaker; a thought gets three shrinking circles; a shout a heavier line. The reading order is then read back from the placed boxes alone and compared with the script. Writes out/balloons.svg (balloons and tails as shapes, lettering as live text lines, to lay over the art), out/balloons.png (the same on a transparent page) and out/balloons.json (panel order, reading order, order_ok, every balloon's box, centre, tail tip and lines, the tails' angle error, overlaps, covered speakers and problems; ok only when nothing failed). Up to 200 lines. Best for the balloons and lettering layer of a comic page or strip from its script. Not for checking text fit and contrast on the finished page: use measure.layout; not for captions on a video: use audio.transcribe for the words and ffmpeg.run to burn them in. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for speech balloons with tails and a checked reading order on a comic page. Not for the panel art itself: use image.cel_ink.

## Choice

- Best for: speech balloons with tails and a checked reading order on a comic page
- Not for: the panel art itself
- Instead: `image.cel_ink`
- Costs: cpu on cpu, start 45.0 s, 1 s per image (estimate)
- Limits: wall 300 s
- Evidence (best_for, row): ops.py OPS['comic.balloons'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['comic.balloons'] params and guidance
- Evidence (instead, row): ops.py OPS['image.cel_ink'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row comic.balloons: writes out/balloons.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row comic.balloons: writes out/balloons.png
- uses [SVG](../format/svg.md) (`format:svg`): ops.py row comic.balloons: writes out/balloons.svg
- uses [boxes](../tool/boxes.md) (`tool:boxes`): ops.py row comic.balloons: its guidance names boxes
- uses [pillow](../tool/pillow.md) (`tool:pillow`): ops.py row comic.balloons: its guidance names Pillow

## Linked from

- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Chun et al., An Automated Procedure for Word Balloon Placement in Cinema Comics (2006)](https://www.springerprofessional.de/en/an-automated-procedure-for-word-balloon-placement-in-cinema-comi/1275664) · Reviewed 2026-12-14 · comic.balloons treats balloon placement as label placement near the speaker while keeping dialogue order, as this paper frames it.
  **Limit** · This operation uses a plain grid search with an order rule, not the paper's own procedure.
