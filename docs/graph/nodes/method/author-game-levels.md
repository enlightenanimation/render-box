# Author readable flat-world game levels with asserted data

Method · `method:author-game-levels`

Treat architecture as gameplay communication on one walkable plane: routes, encounter zones, landmarks, objectives and motivated lighting in deterministic level data, with assertions that collision, navigation and zones agree.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/author-game-levels/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: encounter zones, level design

## When to use

Creating or revising three.js game levels.

## Decide

Keep all gameplay on one plane; use architecture and light to signal routes and threats.

## Inputs

Level data, collision, nav graph, zones.

## Method

Lay routes and landmarks; place zones, gates, pickups and exits; light motivated by sources; write level data deterministically; assert everything walkable sits on the plane; play through on desktop and mobile.

## Expected artifact

Level data and assertions.

## Check

Assertions: collision/nav agreement, route clearance, zone containment, deterministic resets, progress persistence.

## Failure clue

Unreachable objectives, nav links off the plane.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/author-game-levels/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:author-game-levels provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:author-game-levels trigger names 'three'

## Linked from

- [Level data consistency assertions](../verifier/level-data-consistency-assertions.md) (`verifier:level-data-consistency-assertions`) verifies this
