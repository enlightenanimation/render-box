# measure.slides

Render Box operation · `op:measure.slides`

Measures how dense each slide of a .pptx deck is, from the file itself.

- Source: ops.py (OPS['measure.slides'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.slides, 幻灯片密度

## Guidance

Measures how dense each slide of a .pptx deck is, from the file itself. For every slide, in showing order, out/slides.json gives words, elements (text boxes with words, pictures, charts and tables) and empty, the share of the slide no element's box covers. A slide over max_words (default 40) or max_elements (default 6), or under min_empty (default 0.3), is listed under density with what it is over. It reads each slide's own shapes: a shape placed by its layout has no box in the slide, so that slide's empty share is reported and not judged. Speaker notes are not counted. For a deck built as web pages, use measure.layout on each page. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for slide density from a .pptx. Not for web page layout: use measure.layout.

## Choice

- Best for: slide density from a .pptx
- Not for: web page layout
- Instead: `measure.layout`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['measure.slides'] guidance
- Evidence (costs, estimate): design estimate, not a live call: the deck's XML read once
- Evidence (limits, row): ops.py OPS['measure.slides'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.layout'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.slides: writes out/slides.json
- uses [boxes](../tool/boxes.md) (`tool:boxes`): ops.py row measure.slides: its guidance names boxes

## Linked from

- [render-box-slide-deck-and-presentation](../skill/render-box-slide-deck-and-presentation.md) (`skill:render-box-slide-deck-and-presentation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [ECMA-376 Office Open XML file formats](https://ecma-international.org/publications-and-standards/standards/ecma-376/) · Reviewed 2026-12-13 · measure.slides reads each slide's shapes from the .pptx package itself and counts words, elements and uncovered area.
  **Limit** · A shape placed by its layout has no box in the slide, and nothing is rendered: fonts, overflow and animation are not seen. Density limits are defaults, not a rule of good slides.
