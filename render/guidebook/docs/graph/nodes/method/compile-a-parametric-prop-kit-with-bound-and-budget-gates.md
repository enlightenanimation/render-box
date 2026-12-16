# Compile a parametric prop kit with bound and budget gates

Method · `method:compile-a-parametric-prop-kit-with-bound-and-budget-gates`

Author a game prop as a parametric blueprint with semantic material slots, compile it to GLB at default, min and max parameters, and gate grounding, slots, movable nodes, triangles and bytes.

- Source: https://github.com/nexu-io/opengame/blob/fc53426b337effa58685e84f65fc3cda859370d3/.agents/skills/opengame-prop-kit/SKILL.md
- Licence: Apache-2.0
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/opengame)
- Also called: parametric glb, prop kit, semantic material slots, white-box prop

## When to use

A game catalog needs many small recolourable props that stay valid at every exposed parameter value.

## Decide

Fix a closed set of six material slot names so palettes can recolour any prop; treat parameter ranges as part of the contract.

## Inputs

Plain-language prop idea, category, named movable parts, parameter ranges with units.

## Method

Write the blueprint with header metadata (title, tags, movable nodes, each parameter with default and min..max). Compile strictly to GLB and a 4-view preview; recompile at every parameter's default, min and max; check the asset sits on y=0 and is centred, uses only the six slot names, exposes every declared movable node, stays inside a triangle band and a byte cap with no external URIs. Build a labelled contact sheet and inspect silhouette, floating parts and slot separation before syncing the catalog manifest.

## Expected artifact

GLB per prop, 512 px 4-view preview, updated catalog manifest.

## Check

Automatic gate passes at all three parameter points; contact sheet shows a clear silhouette from front, side, top and isometric with no floating or inside-out parts.

## Failure clue

A parameter range written loosely so bound checks are silently skipped; a movable node name that no longer exists after a rename.

## Provenance

nexu-io/opengame .agents/skills/opengame-prop-kit/SKILL.md

## Links

- part of [opengame](../repo/nexu-io--opengame.md) (`repo:nexu-io/opengame`): method:compile-a-parametric-prop-kit-with-bound-and-budget-gates provenance names 'nexu io opengame'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:compile-a-parametric-prop-kit-with-bound-and-budget-gates summary names 'glb'

## Linked from

- [Prop kit GLB contract gate](../verifier/prop-kit-glb-contract-gate.md) (`verifier:prop-kit-glb-contract-gate`) verifies this
