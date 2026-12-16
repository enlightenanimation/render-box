# Make a vertical explainer reel clocked by its voice lines

Method · `method:voice-clocked-paper-explainer-reel`

Six to eight spoken lines, one scene each; a local TTS voices each line, Whisper aligns every word, and props, stamps and counters land on the words naming them; canvas pages captured headless and muxed.

- Source: https://github.com/haiderfarooq3/paper-reel/blob/9c5bc57b5e10a0cf07d3935c91c2ac30971c69b2/SKILL.md
- First published 2026-10-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/haiderfarooq3/paper-reel)
- Also called: faceless reel, paper cutout explainer, voice clocked reel

## When to use

A short faceless explainer reel must be made free and locally.

## Decide

Hook, two or three how-lines, one honest catch, a kicker, a one-word CTA; about 3.5 words per second; check facts at primary sources.

## Inputs

Script JSON, local TTS, whisper.cpp model, Playwright, ffmpeg.

## Method

1) Run the doctor check. 2) Approve the script. 3) Voice each line, join, align words. 4) Read the heard-words count and reword mispronounced lines. 5) One scene per line, splits on words. 6) Render and mux with sound cues.

## Expected artifact

A 9:16 MP4 of 18-25 s.

## Check

Aligner reports all words heard; every claim traced to a source.

## Failure clue

Words the TTS mangles; scenes drifting from their line.

## Provenance

https://github.com/haiderfarooq3/paper-reel (SKILL.md)

## Links

- part of [paper-reel](../repo/haiderfarooq3--paper-reel.md) (`repo:haiderfarooq3/paper-reel`): method:voice-clocked-paper-explainer-reel provenance names 'haiderfarooq3 paper reel'
- requires [Playwright](../tool/playwright.md) (`tool:playwright`): method:voice-clocked-paper-explainer-reel inputs names 'playwright'
- requires [whisper.cpp](../tool/whisper-cpp.md) (`tool:whisper-cpp`): method:voice-clocked-paper-explainer-reel inputs names 'whisper cpp'
