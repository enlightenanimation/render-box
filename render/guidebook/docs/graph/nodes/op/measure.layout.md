# measure.layout

Render Box operation · `op:measure.layout`

Checks the text layout of a frame: layout is an .svg frame (its rect and text elements; groups' translate and opacity are applied, other transforms are listed as unread), a render's own object log (render.trace.v1, out/trace.json of a...

- Source: ops.py (OPS['measure.layout'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: check alignment, layout verification, measure.layout, 布局对齐检查

## Guidance

Checks the text layout of a frame: layout is an .svg frame (its rect and text elements; groups' translate and opacity are applied, other transforms are listed as unread), a render's own object log (render.trace.v1, out/trace.json of a render with trace: true; see measure.trace) or a render.layout.v1 .json trace, {frames: [{t, width, height, background, safe?, elements: [{id, kind: text|box, text, font_px, box: [x, y, w, h], ink?: [x, y, w, h], color, opacity, background?}]}]}, where ink is the text's drawn extent and box its container. Blockers: some text is drawn; every expect text is present; no text past its box or the frame; no two texts overlapping (more than max_overlap_px2, default 0); none outside the safe area (safe_margin of each side, default 0.05); none under min_font_px (default 2% of the height, at least 12); WCAG contrast of each text's colour with its opacity over what lies under it at least min_contrast (default 4.5; 3 for text of 24 px and more). background is the frame's colour under an SVG: a name (white, black) or six hex digits without the # (default ffffff). Writes out/metrics.json with each problem's frame and text and a score from 0 to 1. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.layout: writes out/metrics.json

## Linked from

- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
