# Compile shot prompts only after production units are assembled

Method · `method:compile-shot-prompts-only-after-production-units-are-assembled`

Write each video model prompt from the final assembled unit (shot segment, its bound designs and references, model config) and keep the exact text and attachment plan as review evidence.

- Also called: grounded prompt, prompt unit, storyboard prompt compile, storyboard to prompt

## When to use

Storyboards feed video model cards and prompts drift from what is actually attached.

## Decide

No prompt before the unit's bindings are final; prompts name only adopted identities.

## Inputs

Canvas document: shot, segment, model card, input bindings, script text, correction notes.

## Method

For each video card gather its shot segment, bound design cards and reference outputs (including references still waiting for media), model config and notes; generate structured prompt JSON from that unit only; store the exact editable text and attachment plan with the card for review.

## Expected artifact

Per-card generated prompt plus its input record.

## Check

Every identity named in the prompt has a binding on the card.

## Failure clue

Prompts mentioning characters not attached, regenerated prompts diverging from the reviewed text.

## Provenance

forget-c/jellyfish backend/app/services/directing/storyboard_prompt.py

## Links

- part of [Jellyfish](../repo/forget-c--jellyfish.md) (`repo:forget-c/jellyfish`)
- uses [Write an image-to-video prompt as frozen start, ordered actions and end state](write-an-i2v-prompt-as-frozen-start-ordered-actions-and-end-state.md) (`method:write-an-i2v-prompt-as-frozen-start-ordered-actions-and-end-state`)
