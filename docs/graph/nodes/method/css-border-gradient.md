# Add subtle gradient borders to premium surfaces

Method · `method:css-border-gradient`

Give cards, panels, nav bars and buttons a refined gradient edge highlight using defaults that differ for light and dark themes.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/css-border-gradient/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: border gradient css

## When to use

Surfaces need a premium edge without loud glow.

## Decide

Check light and dark separately; same alpha rarely works for both.

## Inputs

Surfaces, theme tokens.

## Method

Use a padding-box/border-box background or masked pseudo-element; set gradient stops; add hover accent; run quick checks.

## Expected artifact

Gradient-border CSS.

## Check

Quick checks in both themes.

## Failure clue

Edge too bright in dark mode.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/css-border-gradient/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:css-border-gradient provenance names 'mengto skills'
