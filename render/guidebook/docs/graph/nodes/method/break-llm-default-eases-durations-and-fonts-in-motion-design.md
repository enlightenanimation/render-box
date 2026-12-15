# Break LLM default eases, durations and fonts in motion design

Method · `method:break-llm-default-eases-durations-and-fonts-in-motion-design`

Counter the habits models fall into in generated motion graphics: vary eases and durations per tween, ban the most common training-data fonts, declare a palette and real content before writing HTML.

- Source: https://github.com/nateherkai/hyperframes-student-kit/blob/10511e5af86fc47756ea89803b397422e2d89284/.claude/skills/hyperframes/SKILL.md
- First published 2026-04-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/nateherkai/herk-edit-kit)
- Also called: AI-looking motion, banned fonts, house style, motion principles
- 'motion principles' also names, in rank order: `method:animation-systems`

## When to use

A model writes HTML motion graphics and the output looks generic or machine-made.

## Decide

Limit repeated eases within a scene, spread durations, pick a named visual style and a non-default type pairing; use real content, not placeholders.

## Inputs

The brief or script, an optional visual-style file, palette presets.

## Method

Before coding, interpret the prompt into real content, choose light or dark and declare background, ink and accent from a palette preset, choose display and body fonts outside the banned list, and pick a named style. While animating, allow at most two tweens with the same ease per scene, vary speeds, stagger entrances, keep data in one visual space when stats continue, and add motion with purpose.

## Expected artifact

A composition with declared palette, fonts and varied motion.

## Check

Grep the composition for repeated ease strings and banned fonts; review a contact sheet for monotony.

## Failure clue

Every tween uses one ease and 0.4-0.5 s; Inter or Roboto everywhere; lorem placeholders on screen.

## Provenance

nateherkai/hyperframes-student-kit .claude/skills/hyperframes/references/motion-principles.md, typography.md, house-style.md

## Links

- part of [Herk Edit Kit (hyperframes-student-kit)](../repo/nateherkai--hyperframes-student-kit.md) (`repo:nateherkai/hyperframes-student-kit`): method:break-llm-default-eases-durations-and-fonts-in-motion-design provenance names 'nateherkai hyperframes student kit'
- uses [GSAP](../tool/gsap.md) (`tool:gsap`): read in nateherkai/hyperframes-student-kit at 10511e5af86f: .claude/skills/hyperframes/data-in-motion.md names 'gsap'
