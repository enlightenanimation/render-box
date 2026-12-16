# Reverse-prompt a reference video into a recreation prompt

Method · `method:reverse-prompt-a-reference-video-into-a-recreation-prompt`

Ask a vision model to read a reference clip frame by frame and write a generation prompt that recreates it with a supplied character sheet and script.

- Source: no primary locator meeting the rule for this node type has been verified
- Status: proposed
- First published: unknown (no locator is recorded for it)
- Also called: recreate a video, reference to prompt, reverse prompting

## When to use

A client shows a reference video and wants the same shot with their character.

## Decide

Derive the prompt from the reference rather than writing it from memory.

## Inputs

Reference video; character sheet; new script.

## Method

Send the clip to a multimodal model with a request for output settings, shot list, camera, lighting and action per beat; substitute the character sheet and script; generate with a video model.

## Expected artifact

A structured prompt and the regenerated clip.

## Check

Side-by-side frames at the same beats match framing and action.

## Failure clue

Generated clip drifts in timing or framing from the reference.

## Provenance

saved reference

## Linked from

- [Clone a reference clip's style into a validated render template](clone-a-reference-clip-style-into-a-validated-render-template.md) (`method:clone-a-reference-clip-style-into-a-validated-render-template`) alternative to this
