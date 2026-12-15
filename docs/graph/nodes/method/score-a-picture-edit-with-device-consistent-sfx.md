# Score a demo edit with offline SFX that keep one signature per device

Method · `method:score-a-picture-edit-with-device-consistent-sfx`

Inspect the picture and its own audio, mark visible gestures, render a separate SFX track from code recipes, audition it under the original soundtrack, and keep one sound signature per device or surface.

- Source: https://github.com/luminabench/lumina-sfx/blob/81939e56b880532b2cb094954a50c5aa7a2ea302/SKILL.md
- First published 2026-11-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/LuminaBench/lumina-sfx)
- Also called: game sound effects code, procedural sound recipes, sfx for screen recording

## When to use

A product demo, screen recording or game needs sound effects synced to picture without a sample library license chase.

## Decide

Same mouse, one switch; same touchscreen, one tick; ordinary screen taps may stay silent; reserve big hits for featured reveals; compare a quieter family and silence on the busiest passage.

## Inputs

Clip or timeline with frame rate and markers; recipe library; Node.

## Method

1) Inspect the clip. 2) Mark gestures with physical-contact flags and speech intervals. 3) Plan cues; lock approved ones. 4) Render the SFX track and audition under the original. 5) Probe pans and levels at marked times. 6) Audit signature changes before delivery.

## Expected artifact

A separate WAV or Opus SFX track and the cue plan.

## Check

Final audit shows no unexpected signature change per device; levels probed at marked times.

## Failure clue

Clicks on every tap drowning speech; one device changing timbre mid-edit.

## Provenance

https://github.com/luminabench/lumina-sfx (SKILL.md, recipes/)

## Links

- part of [Lumina SFX](../repo/luminabench--lumina-sfx.md) (`repo:luminabench/lumina-sfx`): method:score-a-picture-edit-with-device-consistent-sfx provenance names 'luminabench lumina sfx'

## Linked from

- [Measured sound pass for a motion-graphics video](measured-sound-pass-for-a-motion-graphics-video.md) (`method:measured-sound-pass-for-a-motion-graphics-video`) alternative to this
