# Compile multimodal references into one Seedance prompt

Method · `method:compile-multimodal-references-into-one-seedance-prompt`

Turn raw text, story excerpts and image/video/audio references into one clean Seedance 2.5 prompt that names each asset's role, subject mappings, event states and what must stay consistent, without calling generation itself.

- Source: https://github.com/kadobot/comfyui-h3-continuity-studio/blob/acb407ee6e223e92c61f5e73d703f41c550c6c88/guide/build/prompts.md
- First published 2026-11-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/KadoBOT/ComfyUI-H3-Continuity-Studio)
- Also called: multi-reference video prompt, prompt optimizer, sd25-pe, seedance 2.5
- 'seedance 2 5' also names, in rank order: `model:seedance`

## When to use

A Seedance 2.5 generation needs a prompt from messy input and several references.

## Decide

Preserve the user's intent; assign every asset an explicit role; treat assets as read-only.

## Inputs

Text, references with paths, target mode (t2v, multi-ref, keyframe, edit, extend).

## Method

Classify the task mode; list assets and give each a role and subject mapping; write events in order with states; state consistency constraints; output the prompt only.

## Expected artifact

One submit-ready prompt.

## Check

Every reference cited once with a role; no invented assets.

## Failure clue

Ambiguous asset roles causing identity swaps.

## Provenance

github.com/openstory-so/openstory .agents/skills/sd25-pe

## Links

- alternative to [Write Seedance 2 prompts with @ reference roles](write-seedance-2-prompts-with-at-reference-roles.md) (`method:write-seedance-2-prompts-with-at-reference-roles`): covers 2.5 keyframes, storyboards, blockouts and edits
- part of [H3 Continuity Studio](../repo/kadobot--comfyui-h3-continuity-studio.md) (`repo:kadobot/comfyui-h3-continuity-studio`): graph-locators.json: definition read in kadobot/comfyui-h3-continuity-studio at acb407ee6e223e92c61f5e73d703f41c550c6c88, guide/build/prompts.md
- part of [OpenStory](../repo/openstory-so--openstory.md) (`repo:openstory-so/openstory`): method:compile-multimodal-references-into-one-seedance-prompt provenance names 'openstory so openstory'

## Linked from

- [Compile video prompts from semantic JSON through a fail-closed validator](compile-video-prompts-from-semantic-json-through-a-fail-closed-validator.md) (`method:compile-video-prompts-from-semantic-json-through-a-fail-closed-validator`) alternative to this
