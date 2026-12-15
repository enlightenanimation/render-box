# Readable three.js game cameras with bounds, occlusion and tests

Method · `method:build-game-camera-controls`

One authoritative target, explicit bounds, zoom range, occlusion and reduced-motion policy; smooth position and look-at separately; keep player, threat and objective in frame; add camera regression tests.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-camera-controls/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: camera shake, follow camera, game camera, lock-on

## When to use

Isometric framing, follow, orbit limits, lock-on or touch camera in a game.

## Decide

Readability before cinematics; never bind the camera to jittery render state.

## Inputs

Player target, threats, level geometry.

## Method

Define target and bounds; smooth position and look-at independently; clamp orbit and pitch; resolve occluders; add shake with limits and reduced-motion off switch; write tests.

## Expected artifact

A camera controller with tests.

## Check

Regression tests on framing and bounds; playtest crowded encounters.

## Failure clue

Jitter from binding to animated bones, threats off-screen.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-camera-controls/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-game-camera-controls provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/game-development/build-game-camera-controls/SKILL.md names 'three'
