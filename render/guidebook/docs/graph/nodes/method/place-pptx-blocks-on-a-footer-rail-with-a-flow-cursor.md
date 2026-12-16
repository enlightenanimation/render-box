# Place PPTX blocks on a footer rail with a flow cursor

Method · `method:place-pptx-blocks-on-a-footer-rail-with-a-flow-cursor`

When exporting an HTML deck to PPTX, fix canvas, margin and footer-rail constants once, then place each block through a cursor that advances by block height and raises an error when it would cross the rail.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/plugins/_official/examples/pptx-html-fidelity-audit/SKILL.md
- Licence: Apache-2.0
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: footer rail, pptx layout discipline, python-pptx cursor

## When to use

A python-pptx export of an HTML deck overflows, crops or loses styling on slides it was not tuned on.

## Decide

Replace hand-picked absolute tops with deck-wide rails and a per-slide flow cursor; centre hero stacks by computed height; propagate em to italic runs.

## Inputs

Source HTML deck, the PPTX export and its shape dump, design-system rail values.

## Method

1) Audit first and name the 2-3 systemic causes. 2) Define canvas, margins, content-max-y and footer-top constants. 3) Per slide, take() each block in reading order from the cursor; overflow raises. 4) Pin the footer row edge to edge. 5) Map em/italic spans to italic runs. 6) Re-dump and re-audit.

## Expected artifact

Re-exported PPTX whose blocks never cross the footer rail, plus the before/after audit table.

## Check

Re-run the shape dump and layout verifier: no block bottom beyond the rail, no shape off canvas, italic runs present where the HTML has em.

## Failure clue

Text box fits but its bounding box crosses the rail; hero slides start at the top margin; a slide only renders after hand-nudged offsets.

## Provenance

nexu-io/open-design plugins/_official/examples/pptx-html-fidelity-audit/SKILL.md @cfd8c4f

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:place-pptx-blocks-on-a-footer-rail-with-a-flow-cursor provenance names 'nexu io open design'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0

## Linked from

- [PPTX export vs HTML deck fidelity audit](../verifier/pptx-export-vs-html-deck-fidelity-audit.md) (`verifier:pptx-export-vs-html-deck-fidelity-audit`) verifies this
