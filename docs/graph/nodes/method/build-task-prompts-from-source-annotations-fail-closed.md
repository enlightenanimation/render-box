# Build task prompts from source annotations, fail closed

Method · `method:build-task-prompts-from-source-annotations-fail-closed`

Generate each sample instruction from structured source annotations with an explicit coordinate frame and a list of vague phrases that abort generation.

- Source: https://github.com/hokindeng/omni-reason/tree/1bd15db51f69e215bd903d4873ffe41cc9b9bf03
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/hokindeng/omni-reason)
- Also called: annotation to instruction, grounded prompt, prompt contract
- 'grounded prompt' also names, in rank order: `method:compile-shot-prompts-only-after-production-units-are-assembled`

## When to use

Thousands of instructions must be produced from dataset labels (actions, objects, hands, directions).

## Decide

Assemble text from typed fields; reject the sample rather than emit a vague or ungrounded phrase.

## Inputs

Per-sample annotations (object names, interaction mode, direction vectors, label dictionary with its hash).

## Method

Declare the frame of reference (image-relative or anatomical) in the prompt prefix, map annotation enums to fixed phrases, check label dictionaries by hash, scan the result for banned vague phrases, and audit grounding across all candidates.

## Expected artifact

Instructions that name concrete, source-backed objects and directions.

## Check

Grounding audit over all candidates reports zero vague or ungrounded prompts.

## Failure clue

Phrases like "the object" or "one position to another"; left/right ambiguity.

## Provenance

hokindeng/omni-reason Task_275, 298, 131, 293, 115, 332, 428, 433 prompting modules

## Links

- part of [Omni-Reason](../repo/hokindeng--omni-reason.md) (`repo:hokindeng/omni-reason`): method:build-task-prompts-from-source-annotations-fail-closed provenance names 'hokindeng omni reason'
