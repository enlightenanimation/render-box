# Ship every skill demo with a minimal, a recreate and a remix prompt

Method · `method:minimal-recreate-remix-prompt-set`

Pair each skill's demo with three prompts: a one-line minimal use, a full recreate spec with numbers and acceptance items, and a remix that moves the technique to a new subject.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-cloth-material/PROMPT.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: demo prompts, recreate the demo, remix prompt, skill prompt examples

## When to use

Publishing a skill or technique with a runnable demo that agents should reproduce and generalise.

## Decide

Write all three: minimal shows the trigger, recreate pins the demo exactly, remix proves transfer to a new subject.

## Inputs

The skill, its finished demo file, the numbers that made the demo work.

## Method

Write a minimal prompt that names the skill and the effect in one sentence (optionally 2-3 variants); write a recreate prompt that lists scene, materials, motion, controls, accessibility and acceptance with exact values; write a remix prompt that keeps the mechanism and swaps subject and setting.

## Expected artifact

A PROMPT.md beside each demo with three sections.

## Check

Run the recreate prompt in a fresh agent and compare the result to the demo; run the remix and confirm the mechanism survives a new subject.

## Failure clue

Recreate output drifts from the demo (spec too vague); remix copies the demo's subject instead of the mechanism.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-cloth-material/PROMPT.md (and 160+ demo/PROMPT.md files in MengTo/Skills)

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:minimal-recreate-remix-prompt-set provenance names 'mengto skills'
