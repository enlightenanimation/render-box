# measure.tokens

Render Box operation · `op:measure.tokens`

Checks that a page's styles keep to its design tokens.

- Source: ops.py (OPS['measure.tokens'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.tokens, 设计令牌核对

## Guidance

Checks that a page's styles keep to its design tokens. tokens is a JSON object: color (names to #rrggbb), size (font sizes in px), space (margins, paddings and gaps in px) and pairs (text, on, min: a text colour, its background and the contrast ratio it must reach, 4.5 when not given). styles lists 1 to 32 .css files or .html pages (their style blocks and style attributes). Every colour, every font-size in px and every margin, padding and gap in px must be a token or come through var(); a custom property's own line is where a token is defined and is skipped. out/tokens.json lists each value off the tokens with its file, line and property (the first 200), and each pair's WCAG 2 contrast ratio. It reads the CSS as written, not the computed page: rem, em, calc and named colours are counted as unread, not judged, so pair it with measure.layout on the built page. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for page styles keeping to design tokens. Not for layout of text boxes: use measure.layout.

## Choice

- Best for: page styles keeping to design tokens
- Not for: layout of text boxes
- Instead: `measure.layout`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: styles lists 1 to 32; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['measure.tokens'] guidance
- Evidence (costs, estimate): design estimate, not a live call: text read with regular expressions
- Evidence (limits, row): ops.py OPS['measure.tokens'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.layout'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.tokens: writes out/tokens.json

## Linked from

- [render-box-ui-screen-and-design-system](../skill/render-box-ui-screen-and-design-system.md) (`skill:render-box-ui-screen-and-design-system`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [WCAG 2.2: contrast (minimum)](https://www.w3.org/TR/WCAG22/#contrast-minimum) · Reviewed 2026-12-13 · measure.tokens computes the contrast ratio of each declared text and background pair and holds it to the stated minimum, 4.5 when none is given.
  **Limit** · It reads style text, not the rendered page: colours set by script, images behind text and inherited values are not seen, and a passing ratio does not make a page readable.
