# Calibrated translation prompt with gold pairs and a review envelope

Method · `method:calibrated-translation-prompt-with-gold-pairs-and-review-envelope`

Translate documents with a fixed calibrated prompt: inject only languages and the terminology table, give reviewed whole-document pairs as example turns, and require translation, review and final sections that a strict parser checks.

- Source: https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/.agents/notes/archived/process/2026-07-02-bilingual-docs-and-pairing-gate.md
- First published 2026-08-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepseek-ai/deepseek-harness)
- Also called: few-shot translation, i18n pipeline, translation prompt

## When to use

Generating translated counterparts of docs, captions or UI text that must keep a human-reviewed register and fixed terms.

## Decide

Freeze the prompt as a pipeline asset; priority is meaning and structure, then terminology, then gold-pair voice, then general style.

## Inputs

Source document, target language, terminology table, a few human-reviewed whole-document pairs.

## Method

Render the template with strict placeholders (reject unknown ones). Put each gold pair as one user/assistant turn before the real document. Ask for three ordered sections: draft, clause-by-clause self-review (actors, negation, conditions, quantities), corrected final. Escape delimiter lines with one backslash. Leave unresolved terms unchanged and report them.

## Expected artifact

A final translated document plus a review section listing pending terms.

## Check

Parser requires each section exactly once and nothing outside; terminology forms match the table; a hash sidecar records the consistent pair.

## Failure clue

Style drift whenever guidance docs change: general instructions were injected into the calibrated prompt; broken parse: a body line equals a delimiter tag.

## Provenance

https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/.agents/notes/archived/process/2026-07-23-translation-prompt-v4-contract.md https://github.com/deepseek-ai/deepseek-harness/blob/da0d9842537f4ce472691d53ad9467eaa5a0b0a8/docs/i18n/

## Links

- part of [DeepSeek Harness](../repo/deepseek-ai--deepseek-harness.md) (`repo:deepseek-ai/deepseek-harness`): method:calibrated-translation-prompt-with-gold-pairs-and-review-envelope provenance names 'deepseek ai deepseek harness'
