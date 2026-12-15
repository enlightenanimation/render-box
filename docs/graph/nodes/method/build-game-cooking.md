# Data-driven cooking system with timed batches and bonuses

Method · `method:build-game-cooking`

Define recipes as data rows driving menu, costs, props, timers, servings and effects; build one full meal loop first through inventory, job scheduler and save clock.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-cooking/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: cooking system, crafting, recipes

## When to use

Campfires, pots, ovens and recipes in a village or survival game.

## Decide

One row per recipe drives everything; integrate with existing inventory and scheduler.

## Inputs

Inventory, job scheduler, save clock, recipe balance.

## Method

Implement one meal end to end; add stations with reasons to exist; pose the cook and solve the spoon within the rim; time batches on the save clock; apply temporary bonuses.

## Expected artifact

A cooking system.

## Check

Missing ingredient, no fuel, simultaneous starts, save mid-batch, last portion and stale serve all handled.

## Failure clue

Duplicated servings on concurrent commands, timers not saved.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-cooking/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-game-cooking provenance names 'mengto skills'
