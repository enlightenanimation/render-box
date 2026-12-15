# Refine a procedural asset by bounded reads and exact anchor edits

Method · `method:refine-a-procedural-asset-by-bounded-reads-and-exact-anchor-edits`

Edit a saved procedural 3D program by reading a small source window and replacing an exact anchor against the saved revision, never resending the whole program; review with the same views.

- Source: https://github.com/instruktlabs/kiln/blob/e94c2dd861fe2474af0132783e0580b7bd0105e9/skills/kiln-refine-asset/SKILL.md
- Licence: MIT
- First published 2026-06-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/instruktlabs/kiln)
- Also called: bounded edit, programRef, revision edit

## When to use

An agent-authored code asset needs a repair, variant or proportion change.

## Decide

Keep the requested change separate from redesign; keep exact material and project pins from the saved revision.

## Inputs

saved program reference, revision id, material pins, the requested change

## Method

Render once and keep the returned program reference; find the parameter with a bounded source read; edit the exact anchor; re-render with the same whole-asset and close views; rebuild the saved revision independently and compare artifact hashes before claiming delivery.

## Expected artifact

new revision of editable source plus GLB

## Check

Unrelated source unchanged; same views show only the intended change; rebuild hash matches.

## Failure clue

Agent resends the full program; material pins silently replaced by current project materials.

## Provenance

https://github.com/instruktlabs/kiln@e94c2dd861fe skills/kiln-refine-asset/SKILL.md

## Links

- part of [kiln](../repo/instruktlabs--kiln.md) (`repo:instruktlabs/kiln`): method:refine-a-procedural-asset-by-bounded-reads-and-exact-anchor-edits provenance names 'instruktlabs kiln'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:refine-a-procedural-asset-by-bounded-reads-and-exact-anchor-edits expected_artifact names 'glb'
- uses [kiln](../tool/kiln.md) (`tool:kiln`): method:refine-a-procedural-asset-by-bounded-reads-and-exact-anchor-edits provenance names 'kiln'

## Linked from

- [Asset delivery QA: rebuild, export fidelity, destination behaviour](../verifier/kiln-asset-delivery-qa.md) (`verifier:kiln-asset-delivery-qa`) verifies this
