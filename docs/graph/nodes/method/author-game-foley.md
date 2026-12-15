# Author synchronized game foley cue families

Method · `method:author-game-foley`

Find the frame where the world changes, write event, emitter, material and perspective before sourcing, make a small family of variations, and verify contact against waveform onset in a full mix.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/author-game-foley/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: foley, game sfx

## When to use

Building, harvesting, mining or other action sounds in a game.

## Decide

Sync to the world-changing contact frame, not the button press.

## Inputs

Action animation, material, perspective.

## Method

Pick the contact frame; brief each cue concretely; record or synthesise several variations; trigger with random choice and pitch spread; mix against music and ambience.

## Expected artifact

A cue family integrated in engine.

## Check

Loop a slow action and compare contact frame with waveform onset; play many emitters together at normal volume.

## Failure clue

Sound leading or lagging contact, one repeated sample.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/author-game-foley/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:author-game-foley provenance names 'mengto skills'
- uses [foley.events](../op/foley.events.md) (`op:foley.events`): op:foley.events summary names 'foley'
