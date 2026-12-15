# Drive horizontal scroll scenes from scroll position alone

Method · `method:horizontal-scroll-scenes`

Advance left-to-right chapters on a fixed stage while the user scrolls vertically, with one pure function from normalised scroll to {scene, dwell, move} so every input (drags, skips, reload at depth) lands on the right frame.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/horizontal-scroll-scenes/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: horizontal scroll, scroll-derived state

## When to use

Scene-by-scene horizontal chapters driven by vertical scroll.

## Decide

Derive, never accumulate: no stored current scene, no summed wheel deltas; normalise by scrollHeight minus innerHeight.

## Inputs

Scene list with dwell and transition lengths.

## Method

Compute progress each frame; map to scene index, dwell and move fractions; render everything from that; handle collapsing mobile URL bar via normalisation; record a state signature at positions to prove determinism.

## Expected artifact

A horizontal scene scroller.

## Check

Record a per-position state signature; replay via scrollbar drag, Home/End, anchors, back-forward and reload: signatures match.

## Failure clue

Desync after scrollbar drag or reload; drift on mobile URL-bar collapse.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/horizontal-scroll-scenes/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:horizontal-scroll-scenes provenance names 'mengto skills'

## Linked from

- [Scroll state signature replay](../verifier/scroll-state-signature-replay.md) (`verifier:scroll-state-signature-replay`) verifies this
