# Sources: render-box-documents-diagrams

Every sentence and every line of code in this skill was written for it; nothing below was copied.

- This engine's own op table (`ops.py`) and command builders (`worker/ops_tools.py`): the parameter names and ranges, the input suffixes, the output file names and the refusals for `ppi` and `dpi`.
- `docs/ml-models.md`, "Diagrams and documents": which tools back the three ops.
- Typst (typst.app), https://typst.app/docs/, Apache-2.0 code, docs licence unstated (facts only): `compile`, the project root, `#image`, `#figure`, `#table`, `#pagebreak`, the `{0p}` page placeholder.
- Mermaid CLI, https://github.com/mermaid-js/mermaid-cli, MIT: diagram text in, SVG, PNG or PDF out, themes and background.
- Graphviz, https://graphviz.org/docs/layouts/, EPL-1.0 code, docs licence unstated (facts only): which layout engine suits a hierarchy and which a network.
- pypdfium2, https://pypdfium2.readthedocs.io/, Apache-2.0 OR BSD-3-Clause: opening a PDF and counting its pages.
- **Read and restated (14 Dec 2026)**: https://github.com/terrastruct/d2 (MPL-2.0; release v0.11.0 of 9 Dec 2026; repository first published 5 Sep 2022) , https://d2lang.com/tour/layouts (dagre, ELK open; TALA proprietary, not carried)
