# Reveal a landscape drawing in brush passes on scroll

Method · `method:animate-ink-landscapes`

Compose the finished plate first, then reveal it in irregular brush passes stored in a small mask atlas when the area enters view, settling into the final wash and discarding masks.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/animate-ink-landscapes/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: brush mask animation, ink reveal

## When to use

An illustrated hero or footer background should paint itself in.

## Decide

One-time reveal triggered on entry; decode images and masks before hiding the plate.

## Inputs

Finished plate, line and wash layers, brush mask atlas.

## Method

Order passes around a kept landmark; decode assets; animate line then wash passes; stop after the last stroke; free masks.

## Expected artifact

An ink landscape reveal.

## Check

Replay and compare the end state to the original plate.

## Failure clue

Flash of blank plate before decode; masks kept in memory.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/animate-ink-landscapes/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:animate-ink-landscapes provenance names 'mengto skills'
