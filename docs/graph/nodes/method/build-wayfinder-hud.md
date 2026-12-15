# Responsive fantasy HUD laid out on real gameplay frames

Method · `method:build-wayfinder-hud`

Lay out compass minimap, portrait and vitals, skill icons and logo on dark and bright gameplay frames measured from safe edges, register the illustrated map to the world with three landmarks, and render HUD art after world post-processing.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-wayfinder-hud/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: compass, game HUD, minimap

## When to use

A gameplay overlay with compass, map, vitals and skills.

## Decide

Playable state decides what belongs on screen; a still concept only sets finishes.

## Inputs

Gameplay captures, map art, landmark coordinates.

## Method

Mark aim and hand-sweep areas; place four clusters from safe edges; fit map transform from three non-collinear landmarks; render HUD after post; keep semantic buttons and focus.

## Expected artifact

A responsive HUD and expanded map.

## Check

Walk, turn at a landmark, take damage, spend mana, finish a cooldown, place a waypoint; verify map position agrees.

## Failure clue

HUD over the aim area, map position drifting from the world.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-wayfinder-hud/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-wayfinder-hud trigger names 'skills'
- requires [three](../tool/three.md) (`tool:three`): method:build-wayfinder-hud method names 'three'
