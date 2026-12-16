# Isometric figure geometry audit

Verifier · `verifier:isometric-figure-geometry-audit`

Build-time audit of recorded part shapes: no part passes through another at rest or mid-explode, every end sits on a mount, bends do not pinch, overlaps follow depth order; plus prompt evals.

- Source: https://github.com/wheresryan22/anatomy/blob/1482e8469b0a9e0d8cc18ea2740a01423d29ae80/kit/audit.mjs
- Also called: anatomy audit, painter's order check

## Links

- part of [anatomy](../repo/wheresryan22--anatomy.md) (`repo:wheresryan22/anatomy`): graph-locators.json: definition read in wheresryan22/anatomy at 1482e8469b0a9e0d8cc18ea2740a01423d29ae80, kit/audit.mjs
- verifies [SVG](../format/svg.md) (`format:svg`): read in wheresryan22/anatomy at 1482e8469b0a: evals/evals.json names 'svg file'
- verifies [Explain a concept as a crafted isometric physical object](../method/explain-a-concept-as-a-crafted-isometric-physical-object.md) (`method:explain-a-concept-as-a-crafted-isometric-physical-object`): read in wheresryan22/anatomy at 1482e8469b0a: evals/evals.json names 'isometric illustration'
