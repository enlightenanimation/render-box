# Carry continuity locks from visual settings into every prompt

Method · `method:carry-continuity-locks-from-visual-settings-into-every-prompt`

Keep characters, costumes, sets, props and voices in one visual settings file with named lock phrases, and copy the active locks verbatim into image and video prompts unless a reference image already pins that appearance.

- Source: https://github.com/zenstory-ai/drama-skills/blob/028d8698c5ce18d66dba4d6e975fa82fb294869e/skills/short-drama-assets/references/continuity-and-locks.md
- First published 2026-07-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/zenstory-ai/drama-skills)
- Also called: character consistency, continuity lock, lock words, visual bible
- 'character consistency' also names, in rank order: `method:chain-image-references-for-consistent-generated-characters-and-props`, `method:climb-the-consistency-ladder-from-prompt-baseline-to-trained-model`

## When to use

A multi-episode drama or comic must keep faces, outfits and sets consistent across many generations.

## Decide

Lock text is reused word for word; a reference image that already fixes an appearance replaces its lock text, other active locks stay.

## Inputs

Script, confirmed designs.

## Method

Break the script into characters, looks, sets, props and voices; write each with lock phrases and state changes; write sheet prompts per entry; in storyboards and video prompts paste active locks unchanged; review prompts against the lock list.

## Expected artifact

Visual settings file with locks; prompts citing them.

## Check

Reviewer finds every active lock present verbatim or covered by a reference.

## Failure clue

Paraphrased locks drifting appearance, a costume change not recorded as a state.

## Provenance

zenstory-ai/drama-skills skills/{short-drama-assets,short-drama-image-prompts,short-drama-storyboard}/SKILL.md

## Links

- part of [drama-skills](../repo/zenstory-ai--drama-skills.md) (`repo:zenstory-ai/drama-skills`): method:carry-continuity-locks-from-visual-settings-into-every-prompt provenance names 'zenstory ai drama skills'
- uses [Write an image-to-video prompt as frozen start, ordered actions and end state](write-an-i2v-prompt-as-frozen-start-ordered-actions-and-end-state.md) (`method:write-an-i2v-prompt-as-frozen-start-ordered-actions-and-end-state`): read in zenstory-ai/drama-skills at 028d8698c5ce: AGENTS.md
