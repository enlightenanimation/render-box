# Model solid parts through a transactional CAD MCP

Method · `method:model-solid-parts-through-a-transactional-cad-mcp`

An agent builds watertight solids by evaluating compact declarative code in a strict transaction that rolls back non-manifold results, inspects with lint, and exports to mesh and B-Rep formats.

- Source: https://github.com/wrong-nebula/forma/blob/ef4024e5ae314b951fd5aa147f6e85c9084e0f64/README.md
- First published 2026-12-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/wrong-nebula/sculta)
- Also called: MCP modeling, Sculta, headless CAD
- 'sculta' also names, in rank order: `repo:wrong-nebula/forma`

## When to use

A task needs mechanical parts, enclosures, gears or printable models from an agent.

## Decide

Use strict mode so invalid geometry never lands; checkpoint before risky edits; render and export in the same turn.

## Inputs

Part description; units; target formats.

## Method

Eval code, read the delta report (watertight, non-manifold count, volume, bounding box), inspect with lint and contact graph, checkpoint or roll back, export glb/step/3mf/stl and a 4-view png preview.

## Expected artifact

Watertight solids in requested formats plus previews.

## Check

Watertight flag and zero non-manifold edges; volume and bbox match intent; preview views.

## Failure clue

Accepting a non-strict result with open edges; stale renders after edits.

## Provenance

wrong-nebula/forma SKILL.md, AGENTS.md

## Links

- part of [Forma](../repo/wrong-nebula--forma.md) (`repo:wrong-nebula/forma`): method:model-solid-parts-through-a-transactional-cad-mcp provenance names 'wrong nebula forma'
- uses [3MF](../format/3mf.md) (`format:3mf`): method:model-solid-parts-through-a-transactional-cad-mcp method names '3mf'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:model-solid-parts-through-a-transactional-cad-mcp method names 'glb'
- uses [STEP (ISO 10303)](../format/step.md) (`format:step`): method:model-solid-parts-through-a-transactional-cad-mcp method names 'step'
- uses [STL](../format/stl.md) (`format:stl`): method:model-solid-parts-through-a-transactional-cad-mcp method names 'stl'
