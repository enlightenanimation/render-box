# Isometric figure geometry audit

Verifier · `verifier:isometric-figure-geometry-audit`

Build-time audit of recorded part shapes: no part passes through another at rest or mid-explode, every end sits on a mount, bends do not pinch, overlaps follow depth order; plus prompt evals.

- Source: repo:wheresryan22/anatomy kit/audit.mjs, evals/evals.json
- Also called: anatomy audit, painter's order check

## Links

- verifies [SVG](../format/svg.md) (`format:svg`)
- verifies [Explain a concept as a crafted isometric physical object](../method/explain-a-concept-as-a-crafted-isometric-physical-object.md) (`method:explain-a-concept-as-a-crafted-isometric-physical-object`)
