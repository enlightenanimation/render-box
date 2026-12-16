# Light card groups and borders with one pointer flashlight

Method · `method:gradient-border-flashlight`

Use one document-level pointer as the light source lighting card surfaces and the nearest border segments, including facing borders across gutters.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/gradient-border-flashlight/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: spotlight cards

## When to use

A page wants a subtle page-wide hover light.

## Decide

One listener, at most one animation frame per move; only visible cards.

## Inputs

Card group, gradient borders.

## Method

Listen once at document level; store latest coordinates; schedule one rAF; track visible cards via IntersectionObserver; read rects and set local CSS variables for surface and border gradients.

## Expected artifact

A flashlight hover effect.

## Check

Facing borders across a gap catch the same light; no layout thrash.

## Failure clue

Per-card listeners; reading layout every event.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/gradient-border-flashlight/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:gradient-border-flashlight provenance names 'mengto skills'
