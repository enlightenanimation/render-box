# Shared monster asset contract for web action games

Method · `method:build-game-monster-system`

Build monsters to one contract: semantic joints and sockets, hurtboxes and attack volumes, required animation states, enemy-runtime adapter, LODs and review fixtures, failing any asset with floating attachments, missing states or socket drift.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-monster-system/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: creature contract, hurtbox, monster rig

## When to use

Adding or auditing rigged monsters in a three.js action game.

## Decide

Monsters are gameplay assets that must conform to one shared system.

## Inputs

Monster contract, combat events, state machine, collision API.

## Method

Read the contract; build or import rig; name joints and sockets; author volumes and states; adapt to runtime; build LODs; run conformance checks on fixtures.

## Expected artifact

Conforming monster assets.

## Check

Conformance check fails floating attachments, missing states, pose-derived damage, LOD socket drift or unbounded cost.

## Failure clue

Damage computed from animated pose, sockets moving between LODs.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-monster-system/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-game-monster-system provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): method:build-game-monster-system trigger names 'three'

## Linked from

- [Monster asset conformance check](../verifier/monster-asset-conformance-check.md) (`verifier:monster-asset-conformance-check`) verifies this
