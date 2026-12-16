# Time pixel sprite actions with anticipation, strike and recovery keys

Method · `method:time-pixel-sprite-actions-with-anticipation-strike-recovery-keys`

Animate small sprites as periodic cycles for loops and pose-to-pose keys for actions, using frame-count and millisecond targets per action and longest holds on extreme keys.

- Source: https://github.com/LucasJRamos/spritekiln/blob/17ae0ea8d822b9bb543e539118516ae37d25b114/.claude/skills/spritekiln-animation/SKILL.md
- First published 2026-10-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/LucasJRamos/spritekiln)
- Also called: attack animation, smear frame, sprite animation timing, walk cycle
- 'attack animation' also names, in rank order: `skill:render-box-rigged-character-and-motion-cycle`, `method:game-dev-combat-animation`
- 'walk cycle' also names, in rank order: `skill:render-box-rigged-character-and-motion-cycle`, `method:time-game-animation-phases-and-locomotion-cycles-in-frames`

## When to use

Writing idle, walk, run, attack, hit, death or cast animations for pixel sprites.

## Decide

Loops use only periodic functions of phase; actions use keyed frames with per-key durations.

## Inputs

A rigged sprite spec with channels.

## Method

Loops: frames plus channel expressions periodic in phase. Actions: anticipation keys moving against the strike and held longest, one short strike key with smear and stretch and a forward lunge, then recovery; death ends on a long final key; add gameplay events and sockets.

## Expected artifact

Clips meeting frame and timing targets.

## Check

Seamless loop check; motion-arc sheet of hands and feet; timing against the table.

## Failure clue

Using time instead of phase in loops (seam pop); strike frame too long.

## Provenance

LucasJRamos/spritekiln .claude/skills/spritekiln-animation/SKILL.md

## Links

- part of [SpriteKiln](../repo/lucasjramos--spritekiln.md) (`repo:lucasjramos/spritekiln`): method:time-pixel-sprite-actions-with-anticipation-strike-recovery-keys provenance names 'lucasjramos spritekiln'
