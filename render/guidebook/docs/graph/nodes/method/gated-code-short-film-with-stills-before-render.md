# Make a short film in code through gated steps with stills before long renders

Method · `method:gated-code-short-film-with-stills-before-render`

Quick mode makes one HTML film with Web Audio; Film mode runs six gated steps (style frame, animatic, three.js render, layered sound). Notes become numbers on one plan card; stills precede long renders; -14 LUFS master.

- Source: https://github.com/sarpstar/cinecode/blob/610a8504f8348475ba788082deb576d3ea28348b/SKILL.md
- First published 2026-11-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/sarpstar/cinecode)
- Also called: cinecode, quick mode film, short film with code
- 'cinecode' also names, in rank order: `repo:sarpstar/cinecode`

## When to use

A user wants a short film, ad or music video made entirely with code, together with them.

## Decide

Ask mode (Quick or Film) and purpose (cinematic or ad) first; gate each Film step; look at stills before long renders.

## Inputs

Idea or song or reference video; the user's taste answers.

## Method

1) Ask mode and purpose. 2) Write with the writer prompt. 3) Quick: low-res draft, two revisions, final. Film: style frame, animatic, render, sound, each gated. 4) Track state in a state file; hooks guard the steps. 5) Master to -14 LUFS MP4.

## Expected artifact

MP4 film with its plan card and state file.

## Check

Stills approved before each long render; loudness measured at -14 LUFS.

## Failure clue

Long renders started before the look is agreed; notes left as words instead of numbers.

## Provenance

https://github.com/sarpstar/cinecode (SKILL.md)

## Links

- part of [cinecode](../repo/sarpstar--cinecode.md) (`repo:sarpstar/cinecode`): method:gated-code-short-film-with-stills-before-render provenance names 'sarpstar cinecode'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in sarpstar/cinecode at ebc6e7ed8d3a: SKILL.md names 'ffmpeg'
- uses [three](../tool/three.md) (`tool:three`): method:gated-code-short-film-with-stills-before-render summary names 'three'
