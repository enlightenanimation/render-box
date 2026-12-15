# Find, make and mix sound to the cut with cue checks

Method · `method:find-make-and-mix-sound-to-the-cut-with-cue-checks`

List every on-screen element and its sound from the frames, find candidates by text-to-audio search with a visual sheet, make missing sounds from a learned model of a recording or a designed gesture, fit music to the cut, then mix to platform loudness and check every cue.

- Source: https://github.com/codepawl/creator-generalist/blob/8d0e48ff552a804745e40123d19e9b540df8f40e/plugins/design-sound/skills/design-sound/SKILL.md
- First published 2026-11-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/codepawl/creator-generalist)
- Also called: mix to loudness, sfx search clap, sound design pipeline

## When to use

A video, reel or game needs sound effects, music and a checked mix.

## Decide

Every element that appears gets a sound; paid generation only when the owner names it; licences are warned, not blocking.

## Inputs

the cut or frames, a local sound library index, optional recordings

## Method

Read every frame and list each element at its first frame with a plain description of its sound. Search the library and look at the sheet before choosing (sharp rise for hits). Make sounds by code where none fits. Build the effects stem from an event list, edit a real track to the cut, then duck, carve, master and run the listening checks.

## Expected artifact

an effects stem, music stem and mastered mix

## Check

every listed event has a cue at its frame; loudness meets the platform target

## Failure clue

silent on-screen actions; music edits cutting mid-phrase

## Provenance

codepawl/creator-generalist@8d0e48ff55 plugins/design-sound/skills/design-sound/SKILL.md; codepawl/creator-generalist@8d0e48ff55 plugins/design-sound/skills/design-sound/examples/

## Links

- part of [creator-generalist](../repo/codepawl--creator-generalist.md) (`repo:codepawl/creator-generalist`): method:find-make-and-mix-sound-to-the-cut-with-cue-checks provenance names 'codepawl creator generalist'
