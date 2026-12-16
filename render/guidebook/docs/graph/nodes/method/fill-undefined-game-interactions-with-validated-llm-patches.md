# Fill undefined game interactions with validated LLM patches

Method · `method:fill-undefined-game-interactions-with-validated-llm-patches`

Keep game state and rules as code; when play reaches an undefined interaction the engine raises a typed request, a model modder proposes a patch, and only patches that pass the engine validator, a harm auditor and an economy check enter the world and a shared library of learned rules.

- Source: https://github.com/SihanXU/openworld/blob/0863ec8c3a718ab29ded4096a391c555f3d38a88/packages/ai/docs/AGENTS.md
- First published 2026-09-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/SihanXU/openworld)
- Also called: llm game modder, patch validation, runtime rule synthesis, symbolic world

## When to use

A simulation or game must handle player actions its authors never defined, without letting a model write state directly.

## Decide

The engine owns the contract and the validator; the model only answers requests; the game must still build and play with the AI package deleted.

## Inputs

Hole (undefined leaf) with its signature and brief; current world rules; model backend.

## Method

Raise the hole as a request through one port. Modder pipeline: comprehend, recall similar learned patches, design, verify and repair against derived tests, audit for harm by construction, check economy balance, review, commit, record, reflect. Engine validates before admission; accepted patches append to a library log and can be promoted to shipped rules. Enforce one-way imports with a boundaries test.

## Expected artifact

A patch log of accepted rules and a world that keeps running.

## Check

Validator rejects malformed patches; boundary test passes with the AI package removed; replay saved games with learned patches and no model.

## Failure clue

Model writes world state directly; patches pass tests but break the economy.

## Provenance

https://github.com/SihanXU/openworld/blob/0863ec8c3a718ab29ded4096a391c555f3d38a88/packages/ai/docs/AGENTS.md

## Links

- part of [OpenWorld RPG](../repo/sihanxu--openworld.md) (`repo:sihanxu/openworld`): method:fill-undefined-game-interactions-with-validated-llm-patches provenance names 'sihanxu openworld'

## Linked from

- [LLM modder rule bench and fresh task pool](../verifier/llm-modder-rule-bench-and-fresh-task-pool.md) (`verifier:llm-modder-rule-bench-and-fresh-task-pool`) verifies this
