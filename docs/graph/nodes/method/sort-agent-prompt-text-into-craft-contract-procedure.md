# Sort agent prompt text into craft, contract and procedure

Method · `method:sort-agent-prompt-text-into-craft-contract-procedure`

Rule for agent-facing reference files: keep only design judgment, minimal canonical forms and one owning statement of each procedure; everything else leaves the prompt.

- Source: https://github.com/hugohe3/ppt-master/blob/f2f03da8f81bea8eec6ab680809fcf106cb20041/docs/rules/README.md
- First published 2025-12-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/hugohe3/ppt-master)
- Also called: prompt file hygiene, prompt layers, skill reference style

## When to use

A skill or agent corpus grows and starts diluting the model attention.

## Decide

Each paragraph must be craft, contract or the owning procedure; history, rationale and duplicates go elsewhere.

## Inputs

The skill and reference files the runtime loads.

## Method

Classify each paragraph; keep craft in the file of the phase that decides it, once; put one example and one line of contract beside the craft; state each procedure once in its owner; give sibling files a fixed section skeleton and positive wording.

## Expected artifact

A smaller corpus where every rule has one home.

## Check

A token-budget audit passes and no exact duplicate spans files.

## Failure clue

Same rule restated in several files drifts; model rereads divergent styles.

## Provenance

docs/rules/prompt-layers.md and prompt-style.md, hugohe3/ppt-master@f2f03da8

## Links

- part of [ppt-master](../repo/hugohe3--ppt-master.md) (`repo:hugohe3/ppt-master`): method:sort-agent-prompt-text-into-craft-contract-procedure provenance names 'hugohe3 ppt master'

## Linked from

- [Prompt corpus token-budget audit](../verifier/prompt-corpus-token-budget-audit.md) (`verifier:prompt-corpus-token-budget-audit`) verifies this
