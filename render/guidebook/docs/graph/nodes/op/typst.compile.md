# typst.compile

Render Box operation · `op:typst.compile`

A Typst document to out/document.pdf, or one out/page-NN.png or .svg a page (at most 64 pages).

- Source: ops.py (OPS['typst.compile'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: Typst PDF, typeset document, typst.compile, 文档排版

## Guidance

A Typst document to out/document.pdf, or one out/page-NN.png or .svg a page (at most 64 pages). Every file it imports must be an input; the image's bundled fonts are on the font path. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for Typst documents to PDF or pages. Not for slide decks: use slides.write.

## Choice

- Best for: Typst documents to PDF or pages
- Not for: slide decks
- Instead: `slides.write`
- Costs: cpu on cpu, start 45.0 s, 2 s per call (estimate)
- Limits: svg a page (at most 64 pages); each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['typst.compile'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['typst.compile'] params and guidance
- Evidence (instead, row): ops.py OPS['slides.write'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [typst](../tool/typst.md) (`tool:typst`): ops.py row typst.compile: its guidance names Typst

## Linked from

- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-course-lab-and-tutorial](../skill/render-box-course-lab-and-tutorial.md) (`skill:render-box-course-lab-and-tutorial`) uses this
- [render-box-documents-diagrams](../skill/render-box-documents-diagrams.md) (`skill:render-box-documents-diagrams`) uses this
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-hardware-design-check](../skill/render-box-hardware-design-check.md) (`skill:render-box-hardware-design-check`) uses this
- [render-box-infographic-and-diagram](../skill/render-box-infographic-and-diagram.md) (`skill:render-box-infographic-and-diagram`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-museum-object-study](../skill/render-box-museum-object-study.md) (`skill:render-box-museum-object-study`) uses this
- [render-box-read-text](../skill/render-box-read-text.md) (`skill:render-box-read-text`) uses this
- [render-box-scientific-dataset-visualization](../skill/render-box-scientific-dataset-visualization.md) (`skill:render-box-scientific-dataset-visualization`) uses this
- [render-box-slide-deck-and-presentation](../skill/render-box-slide-deck-and-presentation.md) (`skill:render-box-slide-deck-and-presentation`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-pipeline-print-editorial](../skill/render-pipeline-print-editorial.md) (`skill:render-pipeline-print-editorial`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [render-studio-review](../skill/render-studio-review.md) (`skill:render-studio-review`) uses this
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`) uses this
- [Swiss grid typography](../style/swiss-international-grid.md) (`style:swiss-international-grid`) uses this
- [Identity manual page](../style/swiss-international-grid--identity-manual.md) (`style:swiss-international-grid/identity-manual`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Typst text and font fallback reference](https://typst.app/docs/reference/text/text/) · Reviewed 2026-12-12 · For typst.compile, pin the available fonts in the environment and set font order, fallback and language in the document. Compare glyph positions with an approved proof.
  **Limit** · Disabling fallback can leave missing-glyph boxes. Check line breaks and table overflow and align the PDF coordinate origin before scoring.
- [Typst CLI PNG resolution and project root](https://github.com/typst/typst/blob/main/crates/typst-cli/src/args.rs) · Reviewed 2026-12-12 · typst.compile compiles a .typ document with a local project root and worker font path. PDF produces one file, while per-page exports use numbered filenames.
  **Limit** · ppi applies only to PNG. The project root and font search flags are fixed by the wrapper.
