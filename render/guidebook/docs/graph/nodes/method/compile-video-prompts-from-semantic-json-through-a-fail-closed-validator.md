# Compile video prompts from semantic JSON through a fail-closed validator

Method · `method:compile-video-prompts-from-semantic-json-through-a-fail-closed-validator`

The model writes only semantic JSON under a small strict schema; code compiles the provider's prompt syntax (shots, subjects, camera moves, sound) deterministically, and a local validator fixes single-answer mistakes and rejects the rest before any paid call.

- Source: https://github.com/kadobot/comfyui-h3-continuity-studio/blob/30f7be23dd19ca38733fe9a3eeb5c3c05d2335af/h3_continuity/h3_prompt_validate.py
- Licence: MIT
- First published 2026-11-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/KadoBOT/ComfyUI-H3-Continuity-Studio)
- Also called: h3 prompt compiler, prompt ir, structured prompt forms

## When to use

A video model has a strict prompt grammar that a language model often breaks.

## Decide

Keep a versioned semantic contract; no model-authored provider syntax crosses it; continuation clips get a fixed continuation sentence.

## Inputs

Shot intents, subjects, camera move and speed choices, references, a frozen transport context.

## Method

1) Select a small JSON schema for the current box. 2) Ask the model for semantic fields only. 3) Validate locally: reject syntax tokens in prose, normalise names, fix one-answer slips. 4) Compile to provider syntax. 5) Parse the compiled prompt back into form fields for editing.

## Expected artifact

A compiled prompt plus its semantic JSON, round-trippable through the form.

## Check

Fixture cases compile to expected text and parse back to the same fields.

## Failure clue

Prose fields contain shot markers or tags; camera words conflict with the chosen move.

## Provenance

kadobot/comfyui-h3-continuity-studio h3_prompt_ir.py, h3_prompt_schema.py, h3_prompt_compile.py, h3_prompt_validate.py

## Links

- alternative to [Compile multimodal references into one Seedance prompt](compile-multimodal-references-into-one-seedance-prompt.md) (`method:compile-multimodal-references-into-one-seedance-prompt`): model never emits provider syntax; a versioned IR is compiled and validated in code
- part of [H3 Continuity Studio](../repo/kadobot--comfyui-h3-continuity-studio.md) (`repo:kadobot/comfyui-h3-continuity-studio`): method:compile-video-prompts-from-semantic-json-through-a-fail-closed-validator provenance names 'kadobot comfyui h3 continuity studio'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT

## Linked from

- [H3 prompt compile fixture tests](../verifier/h3-prompt-compile-fixture-tests.md) (`verifier:h3-prompt-compile-fixture-tests`) verifies this
