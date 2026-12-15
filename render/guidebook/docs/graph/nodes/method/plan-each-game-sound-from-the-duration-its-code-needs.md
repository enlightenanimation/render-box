# Plan each game sound from the duration its code needs

Method · `method:plan-each-game-sound-from-the-duration-its-code-needs`

Before generating a voice line or effect, record the moment, type, the duration the playing code requires, delivery, looping and route, then QA the WAV against that plan.

- Source: https://github.com/OpenDCAI/GameFactory-3A/blob/7a066e580d9d801379b317933861e9de53c3af03/agent_skills/asset_qa/audio/SKILL.md
- First published 2026-07-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/OpenDCAI/GameFactory-3A)
- Also called: game audio plan, sfx duration

## When to use

A game needs dialogue, effects, foley or ambience as offline WAV files.

## Decide

Download vs generate, and which model, decided per asset with cost and licence recorded; never imitate a named living voice.

## Inputs

game moment and source, asset type, required duration (fire interval, animation length, loop period), language and voice, perspective, style and loudness intent

## Method

Write the plan fields for each task; generate WAV plus meta; check duration against the code's need, loop seams for looped assets, loudness against intent, and provenance; only then hand to the engine.

## Expected artifact

WAV and meta.json per task

## Check

Measured duration matches the code's timing; loop has no click; loudness within target.

## Failure clue

A gunshot longer than the fire interval; a loop with a seam; unlicensed reference voice.

## Provenance

https://github.com/OpenDCAI/GameFactory-3A@7a066e580d9d agent_skills/asset_qa/audio/SKILL.md

## Links

- part of [GameFactory-3A](../repo/opendcai--gamefactory-3a.md) (`repo:opendcai/gamefactory-3a`): method:plan-each-game-sound-from-the-duration-its-code-needs provenance names 'opendcai gamefactory 3a'
- uses [WAV audio](../format/wav.md) (`format:wav`): method:plan-each-game-sound-from-the-duration-its-code-needs summary names 'wav'
