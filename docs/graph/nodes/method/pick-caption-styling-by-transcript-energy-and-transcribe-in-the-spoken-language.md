# Pick caption styling by transcript energy, transcribed in the spoken language

Method · `method:pick-caption-styling-by-transcript-energy-and-transcribe-in-the-spoken-language`

Transcribe with a multilingual model unless the audio is confirmed English, then read the transcript's energy level and choose caption highlight, exit and cycle techniques to match it.

- Source: https://github.com/nateherkai/hyperframes-student-kit/blob/10511e5af86fc47756ea89803b397422e2d89284/.claude/skills/hyperframes/references/captions.md
- First published 2026-04-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/nateherkai/herk-edit-kit)
- Also called: dynamic captions, karaoke captions, whisper language rule
- 'karaoke captions' also names, in rank order: `skill:render-box-social-short-with-captions`

## When to use

Burned-in word-timed captions are needed for a talking-head or narrated video.

## Decide

Never use an English-only model on audio of unknown language; match caption motion to measured energy, not to taste.

## Inputs

Audio, language if known, the word-level transcript.

## Method

Choose the model by language (explicit language code, English-only model only when the user says English, otherwise auto-detect with a multilingual model). Produce word timings, group words into lines, rate the energy (calm, medium, high) from pace and emphasis, and pick from a technique table (highlight style, exit style, cycle speed). Build captions on the same timeline as the video.

## Expected artifact

Word-timed caption layer matched to the speech.

## Check

Spot-check word timing against audio at several points and confirm the transcript is in the spoken language.

## Failure clue

English-only model translated non-English speech; captions bounce on a calm speaker.

## Provenance

nateherkai/hyperframes-student-kit .claude/skills/hyperframes/references/captions.md and dynamic-techniques.md

## Links

- part of [Herk Edit Kit (hyperframes-student-kit)](../repo/nateherkai--hyperframes-student-kit.md) (`repo:nateherkai/hyperframes-student-kit`): method:pick-caption-styling-by-transcript-energy-and-transcribe-in-the-spoken-language provenance names 'nateherkai hyperframes student kit'
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): method:pick-caption-styling-by-transcript-energy-and-transcribe-in-the-spoken-language provenance names 'hyperframes'
