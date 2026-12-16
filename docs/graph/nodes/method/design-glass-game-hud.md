# Glass game UI tuned over worst-case moving backgrounds

Method · `method:design-glass-game-hud`

Tune translucent toolbars and inspectors against three in-game backgrounds (bright, dark water, busy roofline), building from label and state colours outward with a tinted backing legible even without backdrop blur.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/design-glass-game-hud/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: frosted panel, game menu legibility

## When to use

Translucent controls over moving 3D gameplay.

## Decide

Legibility must survive with backdrop sampling disabled.

## Inputs

Three test backgrounds, label and state colours.

## Method

Set text, value, icon and disabled colours first; add tinted backing; then blur and highlights; anchor inspectors to objects; test while the camera moves.

## Expected artifact

Glass HUD panels.

## Check

Read every label over all three backgrounds in motion, with and without backdrop blur.

## Failure clue

Labels vanishing over snow or busy roofs.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/design-glass-game-hud/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:design-glass-game-hud provenance names 'mengto skills'
