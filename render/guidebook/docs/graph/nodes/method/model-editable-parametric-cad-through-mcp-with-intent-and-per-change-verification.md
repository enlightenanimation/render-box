# Model editable parametric CAD through MCP with intent and per-change verification

Method · `method:model-editable-parametric-cad-through-mcp-with-intent-and-per-change-verification`

An agent builds CAD through MCP so the design stays editable: named parameters, sketches placed on stable references and fully constrained, features chosen for purpose, and status, dimensions, bodies and pictures checked after every change.

- Source: https://github.com/mitcad/mitcad/blob/e89ae06000df3ca2cff7d09dabbdfcc754cc840f/core/mcp/guide/mitcad-modeling/SKILL.md
- Licence: MIT
- First published 2026-10-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/mitcad/Mitcad)
- Also called: agent CAD, design intent, mcp cad, parametric modeling
- 'mcp cad' also names, in rank order: `method:drive-browser-cad-through-mcp-with-checkpoints-and-spec-checks`

## When to use

An agent must create or change a part or assembly that a person will keep editing.

## Decide

Prefer parameters, references and constraints over fixed numbers and loose geometry; pick the feature that keeps the purpose.

## Inputs

Requirements, dimensions, the MCP model reference and topic guides.

## Method

Read the principles guide, then one topic at a time (choosing features, sketches, references, verification, 3D printing). Define named parameters. Place sketches on stable parents and constrain them fully. Order features by intent and name them. After each change query status, dimensions, body count and a picture; recover before continuing. For printing, check orientation, fits and export for the slicer.

## Expected artifact

An editable parametric design with named parameters and a verified body.

## Check

Status clean, sketches fully constrained, expected bodies and dimensions, picture matches intent.

## Failure clue

A fillet or loft that fails after a parameter change, or sketches that drift because they hang on unstable edges.

## Provenance

mitcad/mitcad core/mcp/guide/mitcad-modeling/SKILL.md

## Links

- alternative to [Drive browser CAD through MCP with checkpoints and spec checks](drive-browser-cad-through-mcp-with-checkpoints-and-spec-checks.md) (`method:drive-browser-cad-through-mcp-with-checkpoints-and-spec-checks`): desktop parametric kernel with feature timeline and topic guides read on demand
- part of [MitCad](../repo/mitcad--mitcad.md) (`repo:mitcad/mitcad`): method:model-editable-parametric-cad-through-mcp-with-intent-and-per-change-verification provenance names 'mitcad mitcad'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT

## Linked from

- [Model CAD parts numbers-first in a few batches, checked against your own values](model-cad-parts-numbers-first-in-few-batches-checked-against-own-values.md) (`method:model-cad-parts-numbers-first-in-few-batches-checked-against-own-values`) alternative to this
- [CAD command scripts with expected geometry queries](../verifier/cad-command-script-with-expected-geometry-queries.md) (`verifier:cad-command-script-with-expected-geometry-queries`) verifies this
