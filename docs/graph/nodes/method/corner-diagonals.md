# Apply diagonal-cut corners to controls and panels

Method · `method:corner-diagonals`

Chamfer the corners of buttons, cards and shells with clip-path or SVG while keeping hit areas, borders and focus rings correct.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/corner-diagonals/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: chamfer css, clip-path corners

## When to use

A design wants engineered clipped-corner surfaces.

## Decide

Apply only to buttons, cards, panels and shells; keep the hit area usable.

## Inputs

Component list, chamfer size.

## Method

Clip shape; recreate border along the clip; keep focus outline visible; run quick checks.

## Expected artifact

Chamfered components.

## Check

Quick checks: focus ring visible, border continuous at the cut, hit area unchanged.

## Failure clue

Borders lost at the cut; focus ring clipped.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/corner-diagonals/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:corner-diagonals provenance names 'mengto skills'
