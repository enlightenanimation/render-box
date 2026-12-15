# First-person sword and spell controls with stable grip and parry

Method · `method:build-first-person-spellblade`

Grounded movement with clamped pitch, camera-relative arms solved with two-bone reach from measured bind lengths, a hand pass rendered after the world with depth cleared, and a parry that connects on the visible frame.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-first-person-spellblade/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: first person melee, hand camera, spellblade, two-bone IK
- 'two bone ik' also names, in rank order: `method:place-feet-on-uneven-ground-with-two-bone-ik-and-pelvis-offset`

## When to use

Building or repairing first-person sword and spell play.

## Decide

Keep a world-space pose for gameplay while a separate hand pass handles composition.

## Inputs

Arms rig, weapon, encounter route.

## Method

Set movement root, yaw and pitch; consume mouse look; measure arm segments; solve reach in one space; render world then hands; time parry contact to visible frame; test cast past doorframes.

## Expected artifact

A first-person controller and arms.

## Check

Record the route at narrowest and widest aspect; step grip extension, parry contact and first cast frame.

## Failure clue

Wrist breaks at full extension, parry registering before visible contact.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-first-person-spellblade/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-first-person-spellblade provenance names 'mengto skills'
- uses [three](../tool/three.md) (`tool:three`): read in mengto/skills at 6f5ed48224e2: agent-skills/game-development/build-first-person-spellblade/SKILL.md names 'three'
