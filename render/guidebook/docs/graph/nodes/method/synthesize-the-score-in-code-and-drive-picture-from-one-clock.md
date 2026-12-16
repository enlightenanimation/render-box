# Synthesize the score in code and drive picture from the same clock

Method · `method:synthesize-the-score-in-code-and-drive-picture-from-one-clock`

Write the music as code (Web Audio or offline synthesis) and let one timeline drive both sound events and animation, so hits and motion cannot drift.

- Source: https://github.com/yihui-dev/awesome-opus5-5-videos/blob/92aee2f586ac0715cb3cbcb6384834f98a33383d/prompts/0xcodez-474136.md
- First published 2026-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/yihui-dev/awesome-opus5-5-videos)
- Also called: code music sync, one timeline drives both, web audio soundtrack

## When to use

A code-made video needs music or effects and no licensed audio file is available or wanted.

## Decide

Generate audio from the same score data the animation reads, instead of aligning picture to a finished track afterwards.

## Inputs

A note/event list (tempo, bars, hits), instrument recipes, the animation timeline.

## Method

Write a score structure (tempo, sections, note events); render audio from it with oscillators, noise and reverb; have the animation query the same score at time t (e.g. the key or paw that is sounding); export audio and frames from the one clock and mux.

## Expected artifact

An MP4 whose visual hits coincide with synthesized note onsets.

## Check

Compare onset times detected in the exported audio with the event times the picture uses; differences stay within one frame.

## Failure clue

Audio started by a wall-clock timer drifts from frame-captured picture; visual hits a frame early or late.

## Provenance

github.com/yihui-dev/awesome-opus5-5-videos@92aee2f5 prompts/ (crayon piano, Web Audio launch films)

## Links

- part of [awesome-opus5-5-videos](../repo/yihui-dev--awesome-opus5-5-videos.md) (`repo:yihui-dev/awesome-opus5-5-videos`): method:synthesize-the-score-in-code-and-drive-picture-from-one-clock provenance names 'yihui dev awesome opus5 5 videos'
