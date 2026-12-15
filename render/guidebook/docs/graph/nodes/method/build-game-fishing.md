# Fishing system with believable bites and a tested catch transaction

Method · `method:build-game-fishing`

Give swimmers stable ids, validate casts to reachable wet points, schedule bites and a reel deadline, and make the basket a transaction covered by unit tests before handing catches to cooking.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-fishing/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: cast and reel, catch journal, fishing mechanic

## When to use

Shore fishing, rods and catch decisions in a game.

## Decide

Start with one bank, two fish and one decision worth making.

## Inputs

Water surface, navigation, inventory, input handlers.

## Method

Trace a cast through water and inventory; reject dry targets; animate fish approach; open a reel window; commit catch atomically; offer keep or release; log in journal.

## Expected artifact

A fishing system with tests.

## Check

Node unit tests for reel deadline and basket; play under a bridge, miss a bite, pause, reload with full basket.

## Failure clue

Casts onto land, lost fish on full basket.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-fishing/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-game-fishing provenance names 'mengto skills'
