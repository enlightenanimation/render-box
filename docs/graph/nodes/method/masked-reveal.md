# Reveal headings word by word through a mask with ScrollTrigger

Method · `method:masked-reveal`

Split short headings into words inside overflow masks (a helper keeping spaces, no paid SplitText) and stagger them upward as they enter the viewport.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/masked-reveal/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: masked text reveal

## When to use

Headlines or section intros should reveal word by word on scroll.

## Decide

Use on short text only; keep spaces and links intact.

## Inputs

Heading elements, GSAP, ScrollTrigger.

## Method

Wrap words in mask spans; set initial offset; stagger to zero on enter; reduced-motion shows final text; run quick checks.

## Expected artifact

Masked word reveals.

## Check

Quick checks: spacing preserved, readable final state, reduced motion.

## Failure clue

Lost spaces; long paragraphs animated.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/masked-reveal/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:masked-reveal provenance names 'mengto skills'
