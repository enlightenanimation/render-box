# Mobile-first three.js game controls, HUD and budgets

Method · `method:build-mobile-threejs-games`

Treat mobile as a primary control and performance surface: reachable movement and action controls outside unsafe areas, non-drag alternatives, portrait and landscape HUD, battery and performance budgets, real mobile QA.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-mobile-threejs-games/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: mobile web game, safe area, touch controls
- 'safe area' also names, in rank order: `method:fit-a-game-viewport-by-contain-letterbox-or-responsive-content-rect`

## When to use

Building or testing a three.js game on mobile browsers.

## Decide

Design controls and budgets for phones first, not as a desktop afterthought.

## Inputs

Game controls, HUD, target devices.

## Method

Provide movement, primary actions, targeting and cancel; keep out of safe areas; feedback for held or unavailable actions; lay out HUD for portrait and landscape; set frame and battery budgets; test on real mobile browsers.

## Expected artifact

Mobile controls and responsive HUD.

## Check

Real-device QA in both orientations; frame time within budget.

## Failure clue

Overlapping touch zones, controls under notches.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-mobile-threejs-games/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-mobile-threejs-games provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:build-mobile-threejs-games trigger names 'three'
