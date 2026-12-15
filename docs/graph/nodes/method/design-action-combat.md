# Tactical action combat as explicit, testable state machines

Method · `method:design-action-combat`

Define every combat verb by startup, active window, recovery, cancels, cost, contact shape, outcome, cooldown and feedback, and drive outcomes from authoritative state rather than animation guesses, with deterministic tests.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/design-action-combat/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: combat design, frame data, guard and dodge windows

## When to use

Attack timing, guard, dodge, posture or boss phases in a web game.

## Decide

Combat truth comes from state machines, not animation.

## Inputs

Action list, contact shapes.

## Method

Specify verbs; implement state machines; resolve contact authoritatively; sync feedback; write deterministic tests.

## Expected artifact

Combat state machines and tests.

## Check

Deterministic combat tests; play at real frame rate and distance checking intent, contact, health, sound and VFX agree.

## Failure clue

Hits decided by animation frames that drift with frame rate.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/design-action-combat/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:design-action-combat provenance names 'mengto skills'
