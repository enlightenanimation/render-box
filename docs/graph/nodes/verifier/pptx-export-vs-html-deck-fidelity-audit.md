# PPTX export vs HTML deck fidelity audit

Verifier · `verifier:pptx-export-vs-html-deck-fidelity-audit`

Dump every shape of a python-pptx export (text, box, per-run font, italic, colour), walk the source HTML slides, and fill a per-slide issue table graded critical/high/medium/low: footer overlap, off-canvas, lost italics, uncentred heroes.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/plugins/_official/examples/pptx-html-fidelity-audit/SKILL.md
- Licence: Apache-2.0
- Also called: deck export drift, html to pptx check, pptx audit

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`)
- verifies [PowerPoint deck](../format/pptx.md) (`format:pptx`)
- verifies [Place PPTX blocks on a footer rail with a flow cursor](../method/place-pptx-blocks-on-a-footer-rail-with-a-flow-cursor.md) (`method:place-pptx-blocks-on-a-footer-rail-with-a-flow-cursor`)
