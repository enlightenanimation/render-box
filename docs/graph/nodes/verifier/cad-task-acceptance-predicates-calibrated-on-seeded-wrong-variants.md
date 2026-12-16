# CAD task acceptance predicates calibrated on seeded wrong variants

Verifier · `verifier:cad-task-acceptance-predicates-calibrated-on-seeded-wrong-variants`

Deterministic geometry checks (units, exact object and layer sets, bounds, area, volume, naked edges, solidity, unchanged originals) run on a saved copy with the builder stopped, bound to the artifact hash, and calibrated so known-correct fixtures pass and wrong-scale, wrong-pose, missing-hole, extra-geometry and open-solid variants fail.

- Source: https://github.com/jingcheng-chen/rhinomcp/blob/69cf7122d7632ed31655c4ac01765eb930f82acc/experiments/workflow/README.md
- Also called: cad evaluator, geometry acceptance test, naked edge check, seeded flaw calibration

## Links

- part of [RhinoMCP](../repo/jingcheng-chen--rhinomcp.md) (`repo:jingcheng-chen/rhinomcp`): read in jingcheng-chen/rhinomcp at 69cf7122d763: experiments/workflow/m3-curve-calibration.json

## Linked from

- [Improve an MCP tool surface from agent-run flaws with held-out task families](../method/improve-an-mcp-tool-surface-from-agent-run-flaws-with-held-out-task-families.md) (`method:improve-an-mcp-tool-surface-from-agent-run-flaws-with-held-out-task-families`) uses this
