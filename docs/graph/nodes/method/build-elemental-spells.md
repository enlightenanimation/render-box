# Resolve elemental spell casts so impact, damage and obstacles agree

Method · `method:build-elemental-spells`

Give each cast an id, element, release marker, reach and lifetime; aim from the sight line, test the path from the physical hand against cover, and sync impact visuals, damage, sound and world reaction on one resolved hit.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-combat/build-elemental-spells/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: chain lightning, fireball, hit resolution, spell system

## When to use

Playable spells that need targeting, travel, contact and elemental effects in a real-time 3D game.

## Decide

Resolve the hit once and drive visuals, damage and sound from that one result.

## Inputs

Caster, enemies, obstacles, element definitions.

## Method

Commit cost at the action point; consume release once; clear pending markers on cancel, death and scene change; aim from the sight line and trace from the hand; order chain targets; apply element reactions; depth-test effects.

## Expected artifact

A spell resolution system.

## Check

Test a moving target, a close wall, a miss and enemies on both sides of cover; inspect chain target order.

## Failure clue

Damage through columns, double release, effects that disagree with hits.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-combat/build-elemental-spells/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-elemental-spells provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/game-combat/build-elemental-spells/SKILL.md names 'three'
