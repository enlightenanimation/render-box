# Lit 3D feature objects inside HTML cards that turn on hover

Method · `method:3d-feature-objects`

Give each product feature a small recognisable 3D object in an HTML card, rotate it on hover inside a neutral pivot and ease it back to its composed three-quarter pose.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-feature-objects/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: feature grid 3d, hover turntable, product card 3d

## When to use

A feature grid that needs small interactive 3D illustrations.

## Decide

Keep text and actions in the DOM; render only the object in a bounded area.

## Inputs

Feature list, object silhouettes, card layout widths.

## Method

Pick a silhouette readable at smallest size; build profile-changing parts first; store a three-quarter pose on an inner group inside a turntable pivot; fit the camera to the narrowest card with room for the longest diagonal; turn on hover and ease back on leave.

## Expected artifact

A responsive card grid with per-card three.js objects.

## Check

Test three card widths, stationary hover and pointer crossing between cards; previous object settles, next responds.

## Failure clue

Objects clipping the card on rotation, objects not returning to pose.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/3d-feature-objects/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:3d-feature-objects provenance names 'mengto skills'
- requires [three](../tool/three.md) (`tool:three`): method:3d-feature-objects method names 'three'
