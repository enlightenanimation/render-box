# Freeze prompt text with byte-for-byte golden tests and default-off flags

Method · `method:freeze-prompt-text-with-byte-golden-tests`

Keep all prompt text in one library; tests assert the default output equals captured goldens byte for byte, and new prompt behaviour ships behind a flag whose off state leaves every string identical.

- Source: https://github.com/eren23/openflipbook/blob/862a75b51ade76aa66c3c2e89700bd5534ff5173/apps/modal-backend/tests/test_prompt_library.py
- First published 2026-04-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/eren23/openflipbook)
- Also called: flag default off, prompt golden tests, prompt regression net

## When to use

A product’s prompts are refactored or extended while judged quality must not silently change.

## Decide

Make prompt changes opt-in and provable; re-run judged evals before a flag turns on.

## Inputs

Prompt library module, captured golden strings, feature flags.

## Method

1. Move prompt builders into one package. 2. Capture current strings as goldens. 3. Test default paths byte-equal to goldens; test intent substrings for new modes. 4. Gate new modes behind a flag, default off. 5. Re-prove judged metrics against stored baselines before enabling.

## Expected artifact

A prompt library with golden and intent tests.

## Check

Flag off: every golden test passes unchanged.

## Failure clue

Quality shifts after an unrelated refactor: prompts were not covered by goldens.

## Provenance

eren23/openflipbook apps/modal-backend/tests/test_prompt_library.py, .cursor/rules/openflipbook.mdc

## Links

- part of [openflipbook](../repo/eren23--openflipbook.md) (`repo:eren23/openflipbook`): method:freeze-prompt-text-with-byte-golden-tests provenance names 'eren23 openflipbook'
