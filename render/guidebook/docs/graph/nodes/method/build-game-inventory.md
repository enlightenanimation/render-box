# Atomic typed game inventory with no-loss tests

Method · `method:build-game-inventory`

Keep one typed serialisable item source of truth with stable ids and definitions, and make every pickup, equip, swap and drop an atomic transaction covered by no-loss regression tests and save migration.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-inventory/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: equipment slots, inventory system, loot

## When to use

Building or repairing inventory, loot or equipment.

## Decide

UI references definitions by id; transfers are transactions.

## Inputs

Item schema, save format.

## Method

Model ids, definitions, ownership, stacks, slots and migration version; implement transfers as validated transactions; persist; test that no item is duplicated or lost.

## Expected artifact

An inventory module and tests.

## Check

No-loss regression tests over all transfer kinds and save migrations.

## Failure clue

Item duplication on interrupted swaps, stale stats in UI.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-inventory/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-game-inventory provenance names 'mengto skills'
