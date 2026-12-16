# Generate game music from a typed score or composition definition

Method · `method:generate-game-music-from-a-typed-score-or-composition-definition`

Write a typed module exporting a music definition in one of two modes (exact score for melodies and cues, procedural composition for mood-driven loops and stems), build it, then call the engine generator; SoundFont preset names come from a reference list.

- Source: https://github.com/ippclub/dora-ssr/blob/203225a71f1627b59ee3c35c3b25e04d78a5e1e3/Assets/Doc/skills/music-generation/SKILL.md
- First published 2016-12-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/IppClub/Dora-SSR)
- Also called: adaptive stems, music generation skill, procedural game music, soundfont, typed score

## When to use

A game needs an original cue, loop, stinger, sound effect or adaptive stems.

## Decide

score for exact notes and rhythm; composition for mood/style; pick one mode per definition.

## Inputs

Interfaces file (Music.d.ts), SoundFont preset list, project Music folder.

## Method

Author Music/<Name>.ts exporting the definition; build it; write a command request and run the async generator; listen or measure; record the asset.

## Expected artifact

Audio files (and stems) written into the project.

## Check

Build type-checks the definition; the generator returns files of the expected length.

## Failure clue

Mixing modes in one definition, preset names not in the SoundFont.

## Provenance

IppClub/Dora-SSR@203225a7 Assets/Doc/skills/music-generation/SKILL.md

## Links

- alternative to [music.render](../op/music.render.md) (`op:music.render`): in-engine generator from a typed definition rather than MIDI regions
- part of [Dora SSR](../repo/ippclub--dora-ssr.md) (`repo:ippclub/dora-ssr`): method:generate-game-music-from-a-typed-score-or-composition-definition provenance names 'ippclub dora ssr'
