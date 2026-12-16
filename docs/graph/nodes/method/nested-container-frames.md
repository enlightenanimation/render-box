# Build container-in-container frame layouts

Method · `method:nested-container-frames`

An outer centred container with visible vertical bounds and corner markers holds inset inner containers, each with its own background and rounded frame.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/nested-container-frames/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: nested frames

## When to use

A layout needs layered page structure with visible bounds.

## Decide

Outer container defines global bounds; inner ones inset by padding.

## Inputs

Sections, container widths.

## Method

Define outer container and lines; add corner markers; inset inner frames; vary inner backgrounds.

## Expected artifact

A nested frame layout.

## Check

Inner frames align to outer bounds at all widths.

## Failure clue

Uneven insets.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/nested-container-frames/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:nested-container-frames provenance names 'mengto skills'
