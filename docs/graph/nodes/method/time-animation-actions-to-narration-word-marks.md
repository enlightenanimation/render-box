# Time animation actions to marked words in the narration

Method · `method:time-animation-actions-to-narration-word-marks`

Put named marks before the words an action waits for in the per-beat narration; TTS returns clip lengths and each mark's start time, and the page schedules actions from those marks.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/references/core/sound.md
- Also called: [[mark]], beat clock, narration sync, tts word timings, word marks

## When to use

A narrated animation (lesson, explainer, documentary, short) where pictures must land on spoken words.

## Decide

Put timing in the script as named marks rather than hand-typed seconds; regenerate timings whenever the narration changes.

## Inputs

Per-beat narration with [[name]] marks and optional respellings shown|spoken; a TTS engine with word timings (Edge, Kokoro, or paid voice aligned by local Whisper).

## Method

1) Write short ear-first sentences per beat, a mark right before each word an action needs. 2) Respell hard words for the voice while captions keep the written form. 3) Run TTS: one clip per beat plus a timings file (duration, mark times, caption cues), cached by spoken text so moving a mark is free. 4) In the page, each action asks for m('name', offset). 5) Lint that every mark the code waits for exists in the narration and that narration was not edited after timings were made. 6) Derive mouth shapes for talking puppets from the same word times.

## Expected artifact

Per-beat audio clips, a timings file and a page whose actions fire on words.

## Check

Static lint finds no missing marks or stale timings; contact strips show each named thing appearing as it is said.

## Failure clue

Picture contradicting the voice; marks that match no spoken word; multilingual voices switching accent on short lines; numbers misaligned by the aligner.

## Provenance

DozenTwelve/Papermorph references/core/sound.md, scripts/tts.py, scripts/eleven.py, scripts/mouths.py

## Links

- alternative to [Film a narrated story as one camera move over one designed board](one-camera-over-one-board-word-timed-film.md) (`method:one-camera-over-one-board-word-timed-film`): marks sit inside the script text and drive per-beat actions instead of a single camera path
- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`)
- requires [faster-whisper](../tool/faster-whisper.md) (`tool:faster-whisper`)
- requires [Kokoro](../tool/kokoro.md) (`tool:kokoro`)

## Linked from

- [Static lint of narrated animation pages without a browser](../verifier/static-lint-of-narrated-animation-pages.md) (`verifier:static-lint-of-narrated-animation-pages`) verifies this
