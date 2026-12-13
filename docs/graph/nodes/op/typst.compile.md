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

A Typst document to out/document.pdf, or one out/page-NN.png or .svg a page (at most 64 pages). Every file it imports must be an input; the image's bundled fonts are on the font path. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [typst](../tool/typst.md) (`tool:typst`): ops.py row typst.compile: its guidance names Typst

## Linked from

- [render-box-documents-diagrams](../skill/render-box-documents-diagrams.md) (`skill:render-box-documents-diagrams`) uses this
- [render-box-read-text](../skill/render-box-read-text.md) (`skill:render-box-read-text`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Typst text and font fallback reference](https://typst.app/docs/reference/text/text/) · Reviewed 2026-12-12 · For typst.compile, pin the available fonts in the environment and set font order, fallback and language in the document. Compare glyph positions with an approved proof.
  **Limit** · Disabling fallback can leave missing-glyph boxes. Check line breaks and table overflow and align the PDF coordinate origin before scoring.
- [Typst CLI PNG resolution and project root](https://github.com/typst/typst/blob/main/crates/typst-cli/src/args.rs) · Reviewed 2026-12-12 · typst.compile compiles a .typ document with a local project root and worker font path. PDF produces one file, while per-page exports use numbered filenames.
  **Limit** · ppi applies only to PNG. The project root and font search flags are fixed by the wrapper.
