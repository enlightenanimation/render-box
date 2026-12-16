# Synthesize sound effects from named recipes in code

Method · `method:synthesize-sound-effects-from-named-numpy-recipes`

Make knocks, doors, rain, wind, bells, engines, footsteps and similar effects with small numpy synthesis recipes written to mono MP3s, free and consistent across a series, keeping recorded samples only for sounds no recipe covers.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/scripts/sfx.py
- First published 2026-10-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/DozenTwelve/Papermorph)
- Also called: numpy sound effects, procedural foley, synthesized sfx

## When to use

A film or picture book needs many small effects without a sample library or licences.

## Decide

Synthesize first; bring in a recording only when the sound has no recipe.

## Inputs

Effect names, output folder.

## Method

Run the recipe per name, level to the series loudness, place under the voice, check with the event log that each lands on its picture.

## Expected artifact

Mono MP3 effect files.

## Check

Effects audible under the voice without burying lines; levels consistent.

## Failure clue

Effects louder than speech; synthetic sounds that do not read as the object.

## Provenance

DozenTwelve/Papermorph scripts/sfx.py, scripts/level.py, references/films/effects-and-music.md

## Links

- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`): method:synthesize-sound-effects-from-named-numpy-recipes provenance names 'dozentwelve papermorph'
- uses [MP3 audio](../format/mp3.md) (`format:mp3`): method:synthesize-sound-effects-from-named-numpy-recipes expected_artifact names 'mp3'
