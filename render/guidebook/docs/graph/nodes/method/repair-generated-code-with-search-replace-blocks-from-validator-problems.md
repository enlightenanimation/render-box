# Repair generated code with search/replace blocks from validator problems

Method · `method:repair-generated-code-with-search-replace-blocks-from-validator-problems`

When generated code fails validation, send the listed problems back and ask for minimal SEARCH/REPLACE edits, with a whole-file rewrite only when most of it changes.

- Source: https://github.com/erhanmeydan/kilnframe/blob/73678b69a24b003370a42dbbd9953d5814d20064/packages/core/prompts/repair.md
- First published 2026-10-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/erhanmeydan/kilnframe)
- Also called: repair loop, search replace edit, validator feedback
- 'search replace edit' also names, in rank order: `method:edit-sandbox-code-with-exact-search-replace-and-stop-after-a-failed-match`

## When to use

An LLM-written scene or file fails automated validation.

## Decide

Prefer targeted edits that keep working parts; fall back to a full file in a fence when the fix rewrites most of it.

## Inputs

Current file, list of validation problems.

## Method

Ask for SEARCH blocks copied character-for-character with enough lines to match once, each followed by its replacement; apply, re-validate, repeat with the new problems.

## Expected artifact

A corrected file that passes validation.

## Check

Every SEARCH block matches exactly once; validation passes after applying.

## Failure clue

Non-unique or paraphrased SEARCH text; fixes that break previously passing parts.

## Provenance

erhanmeydan/kilnframe packages/core/prompts/repair.md, repair-whole.md

## Links

- part of [Kilnframe](../repo/erhanmeydan--kilnframe.md) (`repo:erhanmeydan/kilnframe`): method:repair-generated-code-with-search-replace-blocks-from-validator-problems provenance names 'erhanmeydan kilnframe'
