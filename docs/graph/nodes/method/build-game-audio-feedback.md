# Responsive game audio feedback map

Method · `method:build-game-audio-feedback`

Assign distinct prioritised cues to each player-intent and combat state, unlock audio from a gesture, cap voices, release finished nodes and respect mute and accessibility.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-audio-feedback/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: game audio, sound priority, web audio

## When to use

Action, combat or music feedback in a web game.

## Decide

Audio confirms intent and state; avoid constant noise.

## Inputs

Event list, sound assets.

## Method

Map cues for accepted, windup, contact, block, miss, damage, pickup, warning, death and objective; set priorities; unlock on gesture; cap voices; provide subtitles and mute.

## Expected artifact

An audio feedback system.

## Check

Test first interaction, rapid actions, pause, background return, mobile, muted state; memory stable.

## Failure clue

Critical cues masked in crowds, audio silent on mobile.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-game-audio-feedback/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-game-audio-feedback provenance names 'mengto skills'
