# Play exported sprite atlases through a declared atlas contract

Method · `method:play-exported-sprite-atlases-through-a-declared-atlas-contract`

A game reads frames, pivots, facings, events, sockets and root motion only from the atlas JSON contract, with a logic-only runtime that plays clips and a renderer that only draws.

- Source: https://github.com/leduardo99/diorama/blob/37324f92d0916ef6d5cf9ad272a89182a7b8a3f1/docs/api/core.md
- First published 2026-10-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/leduardo99/diorama)
- Also called: atlas contract, engine-agnostic sprites, phaser sprites, sprite runtime

## When to use

Exported sprites must be played in Phaser, a custom renderer or another engine.

## Decide

Never infer meaning from file names; the runtime owns clips and events, the renderer owns pixels; game code imports only the packages and mirrored assets.

## Inputs

Exported assets folder, target engine.

## Method

Read the atlas contract; anchor every frame on its pivot; select row by facing; advance by ground speed; fire events at declared frames; attach items at sockets; sort depth by ground position; mirror exports into the engine's asset folder; keep game code apart from asset source.

## Expected artifact

A playable scene or test bench using the exported sheets.

## Check

Characters stay planted while moving at their ground speed; events fire on the right frame.

## Failure clue

Feet sliding because speed was guessed, animations driven by engine tweens instead of the clip player.

## Provenance

leduardo99/diorama .agents/skills/diorama-game/SKILL.md, docs/api/phaser.md

## Links

- part of [diorama](../repo/leduardo99--diorama.md) (`repo:leduardo99/diorama`): method:play-exported-sprite-atlases-through-a-declared-atlas-contract provenance names 'leduardo99 diorama'
- uses [JSON](../format/json.md) (`format:json`): method:play-exported-sprite-atlases-through-a-declared-atlas-contract summary names 'json'
- uses [phaser](../tool/phaser.md) (`tool:phaser`): method:play-exported-sprite-atlases-through-a-declared-atlas-contract trigger names 'phaser'
