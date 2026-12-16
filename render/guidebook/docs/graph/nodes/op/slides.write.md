# slides.write

Render Box operation · `op:slides.write`

Writes a deck's slides and speaker notes as out/deck.pptx with python-pptx.

- Source: ops.py (OPS['slides.write'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: slides.write, 生成演示文稿

## Guidance

Writes a deck's slides and speaker notes as out/deck.pptx with python-pptx. deck is a JSON file: {size: 16:9 (default) or 4:3, slides: [{title, bullets, notes, image}]}, 1 to 200 slides. bullets is up to 12 lines, each a string or {text, level 0 to 2}; image names one of images, the call's pictures, and is fitted whole beside the text, or under the title when the slide has no lines. The title is 36 pt bold and the lines 22 pt, each piece its own box on a blank layout, so the file opens the same in PowerPoint, Keynote and Google Slides and can be edited there. out/deck.json gives each slide's words, lines and notes. It carries text, pictures and notes, not a page's styling: for a designed deck build pages and use web.pdf, and hand over the .pptx as the editable copy. Check the result with measure.slides. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. Best for .pptx decks with speaker notes. Not for PDF documents: use typst.compile.

## Choice

- Best for: .pptx decks with speaker notes
- Not for: PDF documents
- Instead: `typst.compile`
- Costs: cpu on cpu, start 45.0 s, 3 s per call (estimate)
- Limits: [{title, bullets, notes, image}]}, 1 to 200 slides; bullets is up to 12 lines, each a string or {text, level 0 to 2}; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['slides.write'] guidance
- Evidence (costs, estimate): design estimate, not a live call: python-pptx writes a few boxes a slide
- Evidence (limits, row): ops.py OPS['slides.write'] params and guidance
- Evidence (instead, row): ops.py OPS['typst.compile'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row slides.write: writes out/deck.json
- uses [PowerPoint deck](../format/pptx.md) (`format:pptx`): ops.py row slides.write: writes out/deck.pptx

## Linked from

- [render-box-slide-deck-and-presentation](../skill/render-box-slide-deck-and-presentation.md) (`skill:render-box-slide-deck-and-presentation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [python-pptx documentation](https://python-pptx.readthedocs.io/en/latest/) · Reviewed 2026-12-13 · slides.write writes the deck's slides, bullets, pictures and speaker notes as a .pptx file with python-pptx.
  **Limit** · Each piece is its own text box on a blank layout: there are no themes, masters, animations or charts, and nothing is rendered to check overflow.
