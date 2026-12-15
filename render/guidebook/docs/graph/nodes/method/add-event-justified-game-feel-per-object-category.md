# Add event-justified game feel per object category

Method · `method:add-event-justified-game-feel-per-object-category`

For a working but flat action game, go through each object category (player, enemies, obstacles, projectiles, items), list its events, and add only effects (squash, shake, flash, particles, sound) that each event's role justifies.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/.agents/skills/maximizing-game-feel/SKILL.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: game feel, juice, screen shake, visual hierarchy

## When to use

A game runs correctly but feels lifeless or unreadable.

## Decide

Effects follow event importance and keep play state readable; visuals carry state without HUD text.

## Inputs

Running game, list of object categories and events.

## Method

Inventory events per category; rank by importance; assign response and readability effects; define palette roles and screen hierarchy; implement; play and trim effects that hide information.

## Expected artifact

A game with event-tied feedback and a visual plan.

## Check

Every effect maps to an event; key states read without text.

## Failure clue

Uniform effects everywhere create noise.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/.agents/skills/maximizing-game-feel/SKILL.md; https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/.agents/skills/directing-game-visuals/SKILL.md

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:add-event-justified-game-feel-per-object-category provenance names 'roam game org road machiners'
