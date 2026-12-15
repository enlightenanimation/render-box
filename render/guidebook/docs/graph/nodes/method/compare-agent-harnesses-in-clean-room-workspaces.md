# Compare agent harnesses and models in clean-room workspaces

Method · `method:compare-agent-harnesses-in-clean-room-workspaces`

Run each candidate model/harness in a fresh workspace with the same brief, skills, image budget and time, verify image delivery first, record exact versions, and separate failure kinds.

- Source: https://github.com/instruktlabs/kiln/blob/e94c2dd861fe2474af0132783e0580b7bd0105e9/skills/kiln-batch-dispatch/SKILL.md
- Licence: MIT
- First published 2026-06-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/instruktlabs/kiln)
- Also called: clean room eval, harness comparison, model bake-off
- 'model bake off' also names, in rank order: `method:normalized-model-bake-off-on-one-brief`

## When to use

Choosing between coding agents or models for asset authoring, or checking a skill change.

## Decide

Use the exact requested model id; never substitute a default; rerun after any shared skill change.

## Inputs

brief, installed skills, image budget, time limit, starting asset, harness and model ids

## Method

Create a fresh workspace per candidate with engine source and examples out of reach; run one small trial to prove tools and image forwarding; dispatch; exercise the full revision loop; retain brief, model, harness version, confirmed effort, transcript, source, images and hashes; rebuild saved source independently of claims; review under the same cameras and lights; classify provider, harness, tool/schema, engine and visual-quality failures apart.

## Expected artifact

per-candidate record with outcome class

## Check

Each outcome is reproducible from the retained source and settings.

## Failure clue

An interrupted run counted as an asset; vision support assumed when the harness never forwarded images.

## Provenance

https://github.com/instruktlabs/kiln@e94c2dd861fe skills/kiln-batch-dispatch/SKILL.md

## Links

- part of [kiln](../repo/instruktlabs--kiln.md) (`repo:instruktlabs/kiln`): method:compare-agent-harnesses-in-clean-room-workspaces provenance names 'instruktlabs kiln'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
