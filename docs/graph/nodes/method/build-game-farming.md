# Farming loop from crop choice to harvest and meal

Method · `method:build-game-farming`

Offer meaningful crop choices with previews of harvest, yield and water needs, grow on the game clock with watering and seasons, support partial harvests and worker assignments, and feed yields into the pantry.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-farming/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: crops, farming system, harvest

## When to use

Farming in a village builder or life sim.

## Decide

Make choice visible at planting; reuse the placement grid, clock, jobs and save.

## Inputs

Placement grid, clock, worker jobs, inventory.

## Method

Define fast, high-yield and recurring crops; preview outcomes; simulate growth and watering; assign workers; harvest per cell; store yields.

## Expected artifact

A farming system.

## Check

Water halfway, pause, skip a season, save and load, race a worker for the last cell.

## Failure clue

Double harvest under races, growth not persisting through saves.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-farming/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-game-farming provenance names 'mengto skills'
