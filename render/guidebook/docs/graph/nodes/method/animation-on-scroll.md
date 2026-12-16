# Trigger on-scroll animations with IntersectionObserver

Method · `method:animation-on-scroll`

Provide keyframes, Tailwind-friendly classes and an IntersectionObserver snippet that adds animation classes when elements enter view, once or repeating.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/animation-on-scroll/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: intersection observer, scroll reveal

## When to use

Scroll-reveal or sequenced entrance animations are requested.

## Decide

Decide once vs repeat; respect reduced motion.

## Inputs

Elements, animation style, timing.

## Method

Define keyframes and classes; observe elements with threshold and root margin; add class on entry; unobserve if once; stagger with delays.

## Expected artifact

Scroll-reveal snippet and classes.

## Check

Elements animate once on entry; reduced-motion users see final state.

## Failure clue

Content hidden when JS fails; layout shift from animating layout properties.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/animation-on-scroll/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:animation-on-scroll provenance names 'mengto skills'
