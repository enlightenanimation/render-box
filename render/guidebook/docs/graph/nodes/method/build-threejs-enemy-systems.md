# Data-driven enemy archetypes and movesets

Method · `method:build-threejs-enemy-systems`

Make each enemy an immutable authored definition (ids, stats, presentation, moves, AI hints, rewards) consumed separately by AI, combat, rendering and feedback, with runtime instance state kept apart and deterministic fixtures.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-threejs-enemy-systems/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: archetypes, enemy system, moveset schema

## When to use

Building or refactoring enemy content in three.js action games.

## Decide

Separate authored content from runtime state; one contract for all consumers.

## Inputs

Enemy schema, rig conventions, move timing contracts.

## Method

Define definitions and moves with timing and contact; keep instance state separate; implement consumers; add placeholder fallbacks; write fixtures; validate in production playthrough.

## Expected artifact

Enemy definitions and runtime systems.

## Check

Desktop and mobile playthrough: frame time, draw calls, memory stability, crowd LOD.

## Failure clue

Runtime mutating definitions, AI and combat disagreeing on timing.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-threejs-enemy-systems/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-threejs-enemy-systems provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:build-threejs-enemy-systems trigger names 'three'
