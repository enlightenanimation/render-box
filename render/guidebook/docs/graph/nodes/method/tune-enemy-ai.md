# Legible, bounded, reproducible enemy AI

Method · `method:tune-enemy-ai`

A small named state machine or utility layer with explicit prerequisites, exits, minimum dwell and cooldowns; perception, intent and motion separated; deterministic fixtures for acquisition, loss, obstruction and pressure cases.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/tune-enemy-ai/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: aggro, behaviour states, enemy ai

## When to use

Building or balancing combat enemy AI.

## Decide

Make choices legible to the player and reproducible in tests.

## Inputs

Enemy roster, navigation, combat verbs.

## Method

Name states; define transitions; gather observable inputs; choose intent; move separately; telegraph attacks; write deterministic fixtures for listed scenarios.

## Expected artifact

AI state machines and fixtures.

## Check

Deterministic fixtures for acquisition, loss, obstruction, path failure, crowding, interrupts.

## Failure clue

Flickering states without dwell time, unreadable attacks.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/tune-enemy-ai/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:tune-enemy-ai provenance names 'mengto skills'
