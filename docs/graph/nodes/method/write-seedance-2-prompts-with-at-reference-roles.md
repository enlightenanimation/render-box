# Write Seedance 2 prompts with @ reference roles

Method · `method:write-seedance-2-prompts-with-at-reference-roles`

Write Seedance 2.0 multimodal prompts that bind each uploaded image, video or audio to a role with @ references, then describe camera, effects, extension, edits or beat-matching.

- Also called: @ reference, jimeng video prompt, seedance 2.0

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

- part of [seedance2-skill](../repo/dexhunter--seedance2-skill.md) (`repo:dexhunter/seedance2-skill`)

## Linked from

- [Compile multimodal references into one Seedance prompt](compile-multimodal-references-into-one-seedance-prompt.md) (`method:compile-multimodal-references-into-one-seedance-prompt`) alternative to this
