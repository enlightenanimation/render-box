---
name: render-box-documents-diagrams
description: Make documents and diagrams on Render Box with typst.compile (PDF or page images), mermaid.render and graphviz.render (SVG, PNG, PDF), and prove the result. Load it before you typeset a report or draw a flow, tree or network for a deliverable or a note.
---

# Documents and diagrams on Render Box

Read `render-box` first for the call flow (inputs, `call_start`, `call_wait`). Three ops turn text into a page or a
picture of boxes and arrows. They make things people read: a report, a one-page brief, a flow in a README. They never
make film. Frames are film, not slides: no diagram, card or label goes on a film frame. Use these for the paperwork
around a film, never inside it.

## Pick the op

| You have | Op | Input suffix | Output |
| --- | --- | --- | --- |
| Prose, tables, images, maths to lay out | `typst.compile` | `.typ` | `out/document.pdf`, or `out/page-NN.png` / `.svg` a page |
| Steps, sequence, state or class diagram | `mermaid.render` | `.mmd`, `.mermaid`, `.txt` | `out/diagram.<svg\|png\|pdf>` |
| A graph where you want to pick the layout | `graphviz.render` | `.dot`, `.gv` | `out/graph.<svg\|png\|pdf>` |
| An architecture or system diagram with nested containers | `d2.render` | `.d2` | `out/diagram.svg` |

Read each op's guidance in `ops_list` for its `op_version` and limits. `mermaid.render` runs a browser (Chrome) behind
mermaid-cli; Typst and Graphviz do not. A wrong suffix is refused by name before anything runs.

## The fastest correct paths

1. **A PDF from Typst.** Send `report.typ` and every file it imports (images, a second `.typ`, data) as inputs under
   the exact names the document uses. Call `typst.compile {document: "report.typ"}`. The default format is `pdf`. The
   image's bundled fonts are already on the font path, so name no font file.
2. **A diagram in text.** Send `flow.mmd`; call `mermaid.render {diagram: "flow.mmd", format: "svg"}`. For a PNG
   to place in a page, add `width` (100 to 8192) or `scale` (1 to 4), and `background: "transparent"` if it sits on
   colour. Themes: `default`, `dark`, `forest`, `neutral`.
3. **A big or networked graph.** Send `net.gv`; call `graphviz.render {graph: "net.gv", layout: "dot"}` for a
   hierarchy, `neato` or `fdp` for a network (also `sfdp`, `circo`, `twopi`, `osage`, `patchwork`). `dpi` (36 to 600)
   sizes a PNG or PDF.
4. **A system with boxes inside boxes.** Send `arch.d2`; call `d2.render {diagram: "arch.d2", layout: "elk"}`
   for dense graphs and containers (`dagre`, the default, for plain flows). `theme` takes a D2 theme id, `sketch:
   true` draws it by hand, `pad` sets the margin. It writes SVG only: pass `out/diagram.svg` to `svg.render` for a
   PNG. Check that every node name in the `.d2` appears as text in the SVG.

[`recipes.md`](recipes.md) holds one call body to copy.

## Mistakes people make

- **A missing import.** Typst compiles with the call's folder as its root; a file you did not send as an input is not
  there. Send it, under the same relative name.
- **A param for the wrong format.** `ppi` is for PNG pages only; `dpi` is for PNG and PDF graphs, never SVG. Both are
  refused, not ignored. Typst writes one PNG or SVG a page, at most 64 files, so a long document wants the PDF.
- **Judging by the log.** A call that succeeds proves the compiler ran, not that the page reads well. Look.

## How to prove it

- **Count the pages.** For PNG or SVG output, count the page files in the record (the op's guidance names them `out/page-NN`). For a PDF, run
  `/opt/tools/ml/bin/python` in a `sandbox.run` bash entry and print `len(pypdfium2.PdfDocument("document.pdf"))`
  (pypdfium2 is in the second tool group); compare it with the page count you wrote the document for.
- **Look at it.** Turn the first page or the SVG into a PNG (`typst.compile` with `format: "png"`, or `svg.render` for a Graphviz or Typst SVG, see
  `render-box-image-convert-vector`; for Mermaid ask `mermaid.render` for `format: "png"`, because `svg.render` does not draw its HTML labels and the text vanishes) and read the picture: nothing cut at the margin, no overlapping boxes, every
  label legible. A diagram whose arrows cross where you did not mean them to is a layout problem, so change the
  `layout` or reorder the nodes.
- **Read the text back.** To prove a PDF or PNG carries the words you meant, read it with `render-box-read-text`.
  A page that should have the sentence "Total 42" and does not has failed, whatever the log says.
- **Size.** `media.probe` on a PNG gives its width and height.

## What it cannot do

- No network: a Typst package, a web font or a remote image fails. Send the bytes.
- No film frames, no animation: for those use the picture skills named in `render-box`.
- Mermaid and Graphviz draw the layout they choose. You get no pixel-exact placement, only choice among layouts.
- `typst.compile` writes no video and no HTML.

## Do not

- Do not put a rendered diagram or page on a film frame as content.
- Do not import from the network in a Typst file. The call has no internet, so the call fails.
- Do not loop one call per page. A PDF is one call.

## Choosing and checking image components

For a static chart, save a fixed-size figure with `matplotlib`. For an explorable chart use `plotly` and verify a still at the required viewport before capture. For a score, `vex` draws notation. For equations use TeX Live with a fixed font set. If glyphs drift between a proof and final export, compare the font file and `uharfbuzz` shaping at the same size. Inspect the final page at 100% for clipping.
