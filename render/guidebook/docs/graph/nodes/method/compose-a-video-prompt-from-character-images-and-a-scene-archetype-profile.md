# Compose a video prompt from character images and a scene archetype profile

Method · `method:compose-a-video-prompt-from-character-images-and-a-scene-archetype-profile`

Analyse character reference images and a scene description, classify the scene archetype, and fill a fixed block structure (format, characters, environment, scene profile with tone, energy, stakes and asymmetric intent, visual, directive, behaviour, rules) for a reference-video model.

- Source: https://github.com/shrimbly/node-banana/blob/6ab9ae89d28951d4695841de7527b8c735ce866c/examples/Seedance-2-Parametric-Prompt.json
- First published 2025-12-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/shrimbly/node-banana)
- Also called: character reference video prompt, parametric video prompt, scene archetype, seedance prompt
- 'seedance prompt' also names, in rank order: `method:write-an-i2v-prompt-as-frozen-start-ordered-actions-and-end-state`, `method:assemble-seedance-episode-prompts-with-aligned-reference-numbers-and-grid-cells`

## When to use

A reference-image video model needs a prompt that keeps identities and lets the scene play out naturally.

## Decide

Describe intent, tone and energy instead of fixed choreography; include conditional blocks only for the matching archetype.

## Inputs

Character images, scene description, duration.

## Method

Read identity anchors from each image; pick the archetype and its rhythm; give each character an individual want; write environment in a few sentences; fill the blocks; list encouraged behaviours and rules.

## Expected artifact

One structured prompt per scene.

## Check

Every character has an identity anchor and intent; output follows the block order.

## Failure clue

Shared rather than asymmetric motives giving flat scenes; scripted beats contradicting the free directive.

## Provenance

shrimbly/node-banana examples/Seedance-2-Parametric-Prompt.json

## Links

- part of [Node Banana](../repo/shrimbly--node-banana.md) (`repo:shrimbly/node-banana`): method:compose-a-video-prompt-from-character-images-and-a-scene-archetype-profile provenance names 'shrimbly node banana'
