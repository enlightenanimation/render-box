# slides.marp

Render Box operation · `op:slides.marp`

Turns a Markdown deck into slides with Marp CLI 4.5.1 (MIT) and prints them with the image's Chrome.

- Source: ops.py (OPS['slides.marp'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: Markdown deck 幻灯片, Markdown slides, Marp deck, slides.marp

## Guidance

Turns a Markdown deck into slides with Marp CLI 4.5.1 (MIT) and prints them with the image's Chrome. deck is one .md file: Marp's front matter (marp: true, theme default, gaia or uncover, size 16:9 or 4:3, paginate, header, footer) and slides separated by a line that is --- alone; directives in HTML comments (<!-- _class: lead -->, <!-- backgroundColor: ... -->) and ![bg](picture) backgrounds work. images are the pictures it names, by the same relative paths; nothing is fetched, and emoji stay text. format pdf (default) writes out/deck.pdf, pptx out/deck.pptx (each slide one picture: not editable text), html out/deck.html (one file), png out/slides/slide.001.png and on. out/deck.json gives the slides counted from the Markdown and the pages written; a count that differs fails the call. At most 200 slides. Check the PDF with measure.slides. Best for a text-led talk or report deck written fast from Markdown, with a theme. Not for an editable PowerPoint: use slides.write; not for a designed, animated deck: build a page and use web.pdf or web.capture. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. Best for a Markdown deck turned into printed slides. Not for a designed animated presentation: use slides.write.

## Choice

- Best for: a Markdown deck turned into printed slides
- Not for: a designed animated presentation
- Instead: `slides.write`
- Costs: cpu on cpu, start 45.0 s, 10 s per call (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['slides.marp'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['slides.marp'] params and guidance
- Evidence (instead, row): ops.py OPS['slides.write'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`): ops.py row slides.marp: its guidance names Chrome

## Linked from

- [render-box-slide-deck-and-presentation](../skill/render-box-slide-deck-and-presentation.md) (`skill:render-box-slide-deck-and-presentation`) uses this
- [marp-cli](../tool/marp-cli.md) (`tool:marp-cli`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Marp CLI README](https://github.com/marp-team/marp-cli) · Reviewed 2026-12-14 · slides.marp: Markdown to HTML, PDF, PPTX and images with a browser; PPTX holds rendered pages; editable PPTX is experimental and needs LibreOffice; MIT
  **Limit** · The experimental editable PPTX needs LibreOffice, looks less faithful and drops presenter notes.
- [PDF conversion fails on headless Linux container](https://github.com/marp-team/marp-cli/issues/702) · Reviewed 2026-12-14 · slides.marp: Target closed error; the maintainer points to a browser crash such as memory
  **Limit** · The experimental editable PPTX needs LibreOffice, looks less faithful and drops presenter notes.
- [allow-local-files fails on snap chromium](https://github.com/marp-team/marp-cli/issues/201) · Reviewed 2026-12-14 · slides.marp: local file access is blocked by default for security
  **Limit** · The experimental editable PPTX needs LibreOffice, looks less faithful and drops presenter notes.
