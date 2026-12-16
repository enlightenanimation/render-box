# Append conditional engine pieces to the caller's prompt and freeze them

Method · `method:append-conditional-engine-pieces-to-the-callers-prompt-and-freeze-them`

Leave the caller's text untouched and append topic-tagged engine sentences through one function, each only when its condition holds; freeze every resulting prompt in a table and change one only after a before/after comparison shows improvement.

- Source: https://github.com/aldegad/sprite-gen/blob/42a5a497358b1647b2ac6d5b1a80d3dffdcaacf4/docs/prompt-assembly.md
- First published 2026-05-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/aldegad/sprite-gen)
- Also called: prompt assembly, prompt freeze test, prompt pieces
- 'prompt assembly' also names, in rank order: `method:order-system-prompt-layers-from-stable-to-volatile-for-prompt-caching`, `method:order-system-prompt-sections-for-cache-reuse-and-determinism`

## When to use

A generation engine adds its own instructions (view, reference, layout, background key) to user prompts and regressions creep in when one option changes.

## Decide

One place adds pieces, each guarded by a condition; any change to an existing prompt needs evidence, not a side effect.

## Inputs

Caller prompt, engine options, the list of pieces with conditions.

## Method

Define pieces with a topic and a condition and add them in a fixed order after the caller's text. Generate every prompt over the whole option table through the real entry points and store it as a frozen table. Test that prompts without a new option are byte-identical to the frozen version and that a new option inserts only its piece. When a driver relays the prompt, record what it actually passed and report mismatches.

## Expected artifact

A prompt builder plus frozen prompt tables and tests.

## Check

Freeze test byte-equality; assembly test over the option table.

## Failure clue

Adding an option silently rewords every prompt; a relaying agent paraphrases the prompt.

## Provenance

aldegad/sprite-gen docs/prompt-assembly.md; sprite_gen/gen/prompt_parts.py; tests/gen/test_prompt_freeze.py

## Links

- part of [sprite-gen](../repo/aldegad--sprite-gen.md) (`repo:aldegad/sprite-gen`): method:append-conditional-engine-pieces-to-the-callers-prompt-and-freeze-them provenance names 'aldegad sprite gen'
