# Write a long one-shot video as five-second beats with one camera line

Method · `method:write-a-long-one-shot-video-as-five-second-beats-with-one-camera-line`

Prompt a long continuous shot made of chained generation parts as five-second beats, each one event, with invariants repeated every beat and a single camera move stated once and prepended to every part.

- Source: https://github.com/mrbizarro/phosphene/blob/c741114057b9fad153d9fe0cf9ada02c312833c7/docs/API.md
- First published 2026-04-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/mrbizarro/Phosphene)
- Also called: LTX prompting, beat writing, long take prompt, one shot, video continuation prompt

## When to use

A clip longer than one model pass must read as one continuous shot.

## Decide

One beat per five seconds; scene changes and reveals get their own beat; one camera move for the whole shot.

## Inputs

Start frame designed as a still; subjects; duration; camera move; light and weather; sound cues.

## Method

Design frame one as an image matching the canvas aspect. Write one line per beat leading with movement; give a scene change or reveal its own beat with the approach before it and a slower beat before the turn. Repeat look, palette and sound each beat. State time of day once and never imply another hour. Write one camera line with direction and speed, prepended to every part. Keep dialogue to at most seven words per beat with written silence; never put two speakers in frame while either talks.

## Expected artifact

A beat list and camera line that render as one continuous clip.

## Check

Check each part seam for camera direction or speed change and light drift; retake a drifting part once; measure that spoken lines end inside their beat.

## Failure clue

Skipped scene change hidden at the end of a busy beat, camera stopping at a seam, voice over a closed mouth, time-lapse or montage words causing cuts.

## Provenance

mrbizarro/Phosphene docs/PROMPTING.md @c7411140

## Links

- part of [phosphene](../repo/mrbizarro--phosphene.md) (`repo:mrbizarro/phosphene`): method:write-a-long-one-shot-video-as-five-second-beats-with-one-camera-line provenance names 'mrbizarro phosphene'
- uses [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`): read in mrbizarro/phosphene at c741114057b9: docs/ANALYTICS.md names 'minimax h3'
