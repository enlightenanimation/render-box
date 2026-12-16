# Specify readable, budgeted game VFX before spectacle

Method · `method:create-game-vfx`

For each effect define trigger, owner, duration, meaning, silhouette at camera distance, colour hierarchy, spawn cap, cleanup and reduced-motion equivalent; pool objects and cap particles.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/create-game-vfx/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: game vfx spec, particle budget, telegraph

## When to use

Attacks, impacts, status effects or telegraphs in a three.js game.

## Decide

Gameplay meaning first; separate telegraph, contact, success, failure and status visuals.

## Inputs

Effect list, camera distance.

## Method

Write the spec per effect; pool short-lived objects; reuse materials and geometry; cap particles; avoid per-frame allocation; add quality tiers.

## Expected artifact

Effect specs and implementations.

## Check

Readability at camera distance; frame time with many effects; cleanup leaves no leaks.

## Failure clue

Effects obscuring telegraphs, allocations each frame.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/create-game-vfx/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:create-game-vfx provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:create-game-vfx trigger names 'three'
