# Freeze approved character and style prompt blocks

Method · `method:freeze-approved-character-and-style-prompt-blocks`

Once a person approves test clips, save the exact character and style text blocks with the approval quote and rounds, and copy them verbatim into every later shot prompt.

- Source: https://github.com/kadobot/comfyui-h3-continuity-studio/blob/acb407ee6e223e92c61f5e73d703f41c550c6c88/h3_continuity/still_prompt_preparation.py
- First published 2026-11-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/KadoBOT/ComfyUI-H3-Continuity-Studio)
- Also called: frozen character block, prompt lock, style consistency across clips

## When to use

Generating many standalone video clips that must share one character and drawing style.

## Decide

Never paraphrase locked blocks; vary only action, camera and per-shot content; keep audio routing separate from frozen visual blocks.

## Inputs

Approved test rounds and their prompts.

## Method

Write a lock file with version, approval time, quote, rounds, character block and style block; each shot prompt = locked blocks + shot block + negative constraints; resolution is a separate setting, not edited into the text.

## Expected artifact

A prompt lock JSON and shot prompts that embed it.

## Check

String-compare locked blocks in every prompt; visual review against approved references.

## Failure clue

Line weight or body shape drifts across clips because a block was reworded.

## Provenance

kaomei/stickman-video-director assets/a7/approved-prompt-lock.json; references/a7-prompt-contract.md

## Links

- part of [H3 Continuity Studio](../repo/kadobot--comfyui-h3-continuity-studio.md) (`repo:kadobot/comfyui-h3-continuity-studio`): graph-locators.json: definition read in kadobot/comfyui-h3-continuity-studio at acb407ee6e223e92c61f5e73d703f41c550c6c88, h3_continuity/still_prompt_preparation.py
- part of [stickman-video-director](../repo/kaomei--stickman-video-director.md) (`repo:kaomei/stickman-video-director`): method:freeze-approved-character-and-style-prompt-blocks provenance names 'kaomei stickman video director'

## Linked from

- [Stickman director skill assertion rubric](../verifier/stickman-director-skill-assertion-rubric.md) (`verifier:stickman-director-skill-assertion-rubric`) verifies this
