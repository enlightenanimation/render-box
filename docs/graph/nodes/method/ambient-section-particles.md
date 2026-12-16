# Add a bounded ambient particle atmosphere to one section

Method · `method:ambient-section-particles`

Build petals, snow, sparks or dots as a section-bounded layer with configurable physics, pointer disturbance by one distance force, visibility pausing, responsive limits and reduced-motion fallback.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/ambient-section-particles/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: ambient particles, section particles

## When to use

A section needs gentle autonomous particles supporting its content.

## Decide

Canvas for a few hundred, WebGL beyond; pause when invisible; never page-wide.

## Inputs

Section element, particle shape set, density targets.

## Method

Choose renderer by count; spawn and recycle or settle; apply gravity, wind, sway; one pointer force; pause on intersection/visibility; cap by viewport; reduced-motion static frame.

## Expected artifact

A section particle layer.

## Check

Content contrast never crosses legibility threshold; work stops when off-screen.

## Failure clue

Per-particle listeners; full-screen repulsion; flashes.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/ambient-section-particles/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:ambient-section-particles provenance names 'mengto skills'
