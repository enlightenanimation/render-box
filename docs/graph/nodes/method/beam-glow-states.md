# Wire border-beam glow to real UI states

Method · `method:beam-glow-states`

Use the border-beam React package as a decorative accent on loading, processing, selected, focus and pressed states, with the state still readable from text, shape and semantics when the animation is absent.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/beam-glow-states/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: border beam

## When to use

A card, button, input or agent panel needs a travelling or breathing edge glow for state.

## Decide

Never the only loading cue; skip for operations under about 150 ms.

## Inputs

React component, state source, package API.

## Method

Install and import; choose props per state; wire to real state; align callbacks to transition completion only when needed; reduced-motion fallback.

## Expected artifact

State-wired beam components.

## Check

State readable with animation disabled; beam absent on very short operations.

## Failure clue

Beam as sole progress indicator.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/beam-glow-states/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:beam-glow-states provenance names 'mengto skills'
