# Route each specialist result through one skill and one output schema

Method · `method:route-each-specialist-result-through-one-skill-and-one-output-schema`

A single agent runtime whose main prompt only declares boundaries; each specialist result loads exactly one domain skill and returns one output kind.

- Source: https://github.com/saturndec/waoowaoo/blob/dfec20e32298ed675050329e4a41477024148399/docs/architecture/modules/ai-prompt-output-contract.md
- First published 2026-01-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/waooAI/waoowaoo)
- Also called: agent instruction hierarchy, output contract, skill routing
- 'skill routing' also names, in rank order: `method:keep-a-harness-system-prompt-minimal-and-route-work-to-skills`

## When to use

An agent produces several kinds of creative artifacts (script, assets, video prompts, music).

## Decide

Keep domain method out of the main prompt; one runtime, no child threads per specialty.

## Inputs

Instruction layers, skill registry, output-kind schemas.

## Method

Main prompt states scope, ownership, routing and locale; for each result, load the skill (core body + specialty body + its single schema) as the full method contract and validate the result against that schema.

## Expected artifact

Structured results each tied to one skill and schema.

## Check

Schema validation per result; no domain rules duplicated in the main prompt.

## Failure clue

Main prompt restating domain checklists that drift from the skills.

## Provenance

saturndec/waoowaoo docs/architecture/modules/ai-prompt-output-contract.md

## Links

- part of [waoowaoo](../repo/saturndec--waoowaoo.md) (`repo:saturndec/waoowaoo`): method:route-each-specialist-result-through-one-skill-and-one-output-schema provenance names 'saturndec waoowaoo'
