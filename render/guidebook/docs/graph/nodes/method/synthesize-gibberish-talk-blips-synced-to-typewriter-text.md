# Synthesize gibberish talk blips synced to typewriter text

Method · `method:synthesize-gibberish-talk-blips-synced-to-typewriter-text`

Give characters Animal Crossing style voices without TTS: one short pitched blip per character or word token, pitch rising on questions and falling on ellipses, timed so a typewriter reveal at the same step stays in sync.

- Source: https://github.com/hakihakii/bibibobo/blob/f16f57e17abaa03d0c23ed2df9506a8703c470fe/README.en.md
- First published 2026-11-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/hakihakii/bibibobo)
- Also called: character babble sound, talk blips, text blip audio

## When to use

A video, game or chat UI needs characters to speak without real voice.

## Decide

Pick a voice by scale, formant and chirp; distinct values per character; export WAV for engines, synthesize live for web.

## Inputs

Dialogue lines, voice parameters, step seconds per character.

## Method

1) Tokenise: each CJK character, English word or number string is one blip; punctuation takes no time. 2) Sawtooth source through two band-pass formant filters; hash each token to pick pitch from a MIDI scale and mouth shape. 3) Raise the tail on question marks, the whole line on exclamations, slide down on ellipses. 4) Start blip i at 0.02 + i*step and add a gap between sentences. 5) Reveal text at the same step; stop the previous line before a new one.

## Expected artifact

WAV per line or live audio buffer.

## Check

Duration close to tokens x step; audio plays; reveal and sound align.

## Failure clue

Overlapping lines when the previous one is not stopped; similar voices for different characters.

## Provenance

hakihakii/bibibobo skills/bibibobo/SKILL.md

## Links

- part of [bibibobo](../repo/hakihakii--bibibobo.md) (`repo:hakihakii/bibibobo`): method:synthesize-gibberish-talk-blips-synced-to-typewriter-text provenance names 'hakihakii bibibobo'
- uses [WAV audio](../format/wav.md) (`format:wav`): method:synthesize-gibberish-talk-blips-synced-to-typewriter-text decision names 'wav'
