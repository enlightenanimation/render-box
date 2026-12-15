# Cut a music bed to land its last note on the film's end and check it under the voice

Method · `method:cut-a-music-bed-to-end-on-the-film-end-and-check-it-under-the-voice`

Trim the recording so its last note lands on the final frame, level clips to one loudness, and check that each spoken line stays audible over the bed.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/scripts/music.py
- First published 2026-10-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/DozenTwelve/Papermorph)
- Also called: ducking check, end on the cut, music bed, voice over music check

## When to use

A narrated film has one music track under its voice.

## Decide

Fit music to the film's length from the end backwards; voice intelligibility wins over music level.

## Inputs

Film length and beat times, a licensed recording, narration clips.

## Method

1) Cut the recording so the ending aligns with the last frame. 2) Normalise voices and effects to a loudness target with peak limiting. 3) Measure the bed level in speech pauses and under each line. 4) Lower or duck where a line is masked.

## Expected artifact

A music track fitted to the film and a per-line masking report.

## Check

Every line passes the over-the-bed check; music ends on the final frame.

## Failure clue

Music that stops early or is faded abruptly; lines buried under a crescendo.

## Provenance

DozenTwelve/Papermorph scripts/music.py, scripts/level.py

## Links

- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`): method:cut-a-music-bed-to-end-on-the-film-end-and-check-it-under-the-voice provenance names 'dozentwelve papermorph'
