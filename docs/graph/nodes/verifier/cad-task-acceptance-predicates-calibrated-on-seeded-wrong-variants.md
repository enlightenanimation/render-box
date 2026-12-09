# CAD task acceptance predicates calibrated on seeded wrong variants

Verifier · `verifier:cad-task-acceptance-predicates-calibrated-on-seeded-wrong-variants`

Deterministic geometry checks (units, exact object and layer sets, bounds, area, volume, naked edges, solidity, unchanged originals) run on a saved copy with the builder stopped, bound to the artifact hash, and calibrated so known-correct fixtures pass and wrong-scale, wrong-pose, missing-hole, extra-geometry and open-solid variants fail.

- Also called: cad evaluator, geometry acceptance test, naked edge check, seeded flaw calibration

## Links

- part of [RhinoMCP](../repo/jingcheng-chen--rhinomcp.md) (`repo:jingcheng-chen/rhinomcp`)
- uses [Validate a judge metric against labelled examples](../method/validate-a-judge-metric-against-labelled-examples.md) (`method:validate-a-judge-metric-against-labelled-examples`)
- verifies [Rhino 3D](../tool/rhino.md) (`tool:rhino`)

## Linked from

- [Improve an MCP tool surface from agent-run flaws with held-out task families](../method/improve-an-mcp-tool-surface-from-agent-run-flaws-with-held-out-task-families.md) (`method:improve-an-mcp-tool-surface-from-agent-run-flaws-with-held-out-task-families`) uses this
