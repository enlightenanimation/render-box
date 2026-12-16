# Align diagonal guides to responsive content edges

Method · `method:align-diagonal-guides`

Anchor vertical guide rails to real content edges, join them with mirrored SVG diagonals meeting at centred hollow squares, and animate only the entry stroke.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/align-diagonal-guides/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: svg guide lines

## When to use

A layout wants structural guide lines that stay aligned at all widths.

## Decide

Anchor few guides to elements that already form a grid; collapse pairs on narrow frames.

## Inputs

Layout elements, SVG overlay.

## Method

Measure content edges; place rails; draw mirrored diagonals; centre squares on intersections; shorten diagonals before moving content on narrow screens; honour reduced motion.

## Expected artifact

An SVG guide overlay aligned to content.

## Check

Resize through breakpoints; each endpoint within half a CSS pixel of its rail centre at 125% zoom and 2x density.

## Failure clue

Guides drifting off content at zoom; overlay blocking clicks.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/align-diagonal-guides/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:align-diagonal-guides provenance names 'mengto skills'
