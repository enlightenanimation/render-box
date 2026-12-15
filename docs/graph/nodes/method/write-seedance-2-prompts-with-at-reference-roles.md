# Write Seedance 2 prompts with @ reference roles

Method · `method:write-seedance-2-prompts-with-at-reference-roles`

Write Seedance 2.0 multimodal prompts that bind each uploaded image, video or audio to a role with @ references, then describe camera, effects, extension, edits or beat-matching.

- Source: https://github.com/dexhunter/seedance2-skill/blob/516284d5bab58361bfdfed3cc96cee3e837d4c44/SKILL.md
- First published 2026-02-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/dexhunter/seedance2-skill)
- Also called: @ reference, jimeng video prompt

## When to use

A Seedance 2.0 video uses reference media.

## Decide

Name each reference by @ and say what it controls (subject, motion, camera, sound).

## Inputs

References, intent, duration.

## Method

Assign roles; describe shot by time; specify camera moves to copy from a reference; add audio sync if music given.

## Expected artifact

A prompt with @ bindings.

## Check

Every @ reference used once with a clear role.

## Failure clue

Two references fighting for the same role.

## Provenance

github.com/dexhunter/seedance2-skill SKILL.md

## Links

- part of [seedance2-skill](../repo/dexhunter--seedance2-skill.md) (`repo:dexhunter/seedance2-skill`): method:write-seedance-2-prompts-with-at-reference-roles provenance names 'dexhunter seedance2 skill'

## Linked from

- [Compile multimodal references into one Seedance prompt](compile-multimodal-references-into-one-seedance-prompt.md) (`method:compile-multimodal-references-into-one-seedance-prompt`) alternative to this
