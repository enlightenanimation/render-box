# Write an image-to-video prompt as frozen start, ordered actions and end state

Method · `method:write-an-i2v-prompt-as-frozen-start-ordered-actions-and-end-state`

Describe a shot as the frozen opening state, then the actions in causal order with contacts and landing points, then the observable end pose, with camera motion and sound described separately.

- Source: https://github.com/forget-c/jellyfish/blob/f85abf5bae79ab5bc17f2a2ea0d13b5e647e51ff/backend/app/assistant_skills/video-generation/SKILL.md
- First published 2026-03-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/Forget-C/Jellyfish)
- Also called: action order prompt, i2v prompt, seedance prompt, start end frame prompt, video prompt structure
- 'seedance prompt' also names, in rank order: `method:assemble-seedance-episode-prompts-with-aligned-reference-numbers-and-grid-cells`, `method:compose-a-video-prompt-from-character-images-and-a-scene-archetype-profile`

## When to use

A storyboard shot with adopted start and end frames must be turned into a video model prompt.

## Decide

One main action and one main camera move per shot; if actions conflict, lengthen, cut actions or split the shot rather than cram.

## Inputs

Adopted first and last frames, character positions, shot duration, dialogue, reference images and their roles.

## Method

Write the opening as a still (weight, facing, gaze, what each hand holds, distances), not an intention. Chain actions by trigger with subject, direction, contact and resting point; add a simultaneous change only if it really co-occurs. End with stance, gaze, hands and object positions. Describe the camera separately: fixed, or when it starts, direction, speed change and final framing. Write dialogue verbatim in order with speaker and moment, or name the ambient bed. With a real start frame do not repeat appearance; with only character sheets state framing and position. Use relative timing words when the model lacks exact segments.

## Expected artifact

One copyable prompt per shot, citing which parts came from existing settings and which are new proposals.

## Check

Generated clip starts and ends on the adopted frames, actions happen in order, camera ends on the stated framing.

## Failure clue

Actions bunched into the first second, start frame written as 'about to', random camera drift, repeated or swallowed dialogue.

## Provenance

forget-c/jellyfish backend/app/assistant_skills/video-generation/SKILL.md; zenstory-ai/drama-skills docs/seedance-prompt-writing.md, skills/short-drama-video-prompts/references/video-prompt-guide.md

## Links

- part of [Jellyfish](../repo/forget-c--jellyfish.md) (`repo:forget-c/jellyfish`): method:write-an-i2v-prompt-as-frozen-start-ordered-actions-and-end-state provenance names 'forget c jellyfish'
- part of [drama-skills](../repo/zenstory-ai--drama-skills.md) (`repo:zenstory-ai/drama-skills`): method:write-an-i2v-prompt-as-frozen-start-ordered-actions-and-end-state provenance names 'zenstory ai drama skills'

## Linked from

- [Carry continuity locks from visual settings into every prompt](carry-continuity-locks-from-visual-settings-into-every-prompt.md) (`method:carry-continuity-locks-from-visual-settings-into-every-prompt`) uses this
- [Compile shot prompts only after production units are assembled](compile-shot-prompts-only-after-production-units-are-assembled.md) (`method:compile-shot-prompts-only-after-production-units-are-assembled`) uses this
- [Generation request check card, before and after generation](../verifier/generation-request-check-card-before-and-after.md) (`verifier:generation-request-check-card-before-and-after`) verifies this
- [Isolated blind pairwise skill-arm evaluation](../verifier/isolated-blind-pairwise-skill-arm-eval.md) (`verifier:isolated-blind-pairwise-skill-arm-eval`) verifies this
