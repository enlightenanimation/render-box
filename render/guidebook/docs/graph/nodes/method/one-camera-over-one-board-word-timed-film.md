# Film a narrated story as one camera move over one designed board

Method · `method:one-camera-over-one-board-word-timed-film`

All photos, clippings, maps and numbers live on one large board drawn with Skia; a monotone spline camera with log zoom and handheld drift travels between them, and every hit lands on the narrator's word from a timing file.

- Source: https://github.com/moh4696/cinematic-skill/blob/bf435561c6203f90f971300efe952b68b5ec3417/skills/cinematic-film/SKILL.md
- First published 2026-11-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/Moh4696/cinematic-skill)
- Also called: documentary from code, evidence board film, vox style explainer
- 'documentary from code' also names, in rank order: `method:build-a-documentary-from-traced-facts-and-public-domain-pictures`
- 'vox style explainer' also names, in rank order: `skill:render-box-data-and-documentary-story`

## When to use

A documentary, explainer or launch story with narration must look cinematic without footage.

## Decide

One world and one continuous camera; tempo fit of voice limited to 0.90-1.15x; free-licence images only.

## Inputs

Script, voice takes, licensed images, map data.

## Method

1) Beat table with chronology lint. 2) Scratch voice to time the film. 3) Split takes into lines and build timing.json. 4) Fetch images with licences and credits. 5) Build the board and camera keys from word cues. 6) Spotlight the hero, add film finish. 7) Review stills and contact strips, then a memory-safe parallel render. 8) Synthesise effects from the cue list, duck and normalise the mix, burn captions.

## Expected artifact

MP4 with SRT and credits.md.

## Check

Contact strips at cue times show the named item; chronology lint passes.

## Failure clue

Hits landing off the spoken word; out-of-memory parallel renders; non-free images.

## Provenance

https://github.com/moh4696/cinematic-skill (skills/cinematic-film/SKILL.md, PROMPT.md)

## Links

- part of [cinematic-skill](../repo/moh4696--cinematic-skill.md) (`repo:moh4696/cinematic-skill`): method:one-camera-over-one-board-word-timed-film provenance names 'moh4696 cinematic skill'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in moh4696/cinematic-skill at bf435561c620: PROMPT.md names 'ffmpeg'
- uses [Skia](../tool/skia.md) (`tool:skia`): method:one-camera-over-one-board-word-timed-film summary names 'skia'

## Linked from

- [Build a narrated documentary from traced facts and licence-checked public-domain pictures](build-a-documentary-from-traced-facts-and-public-domain-pictures.md) (`method:build-a-documentary-from-traced-facts-and-public-domain-pictures`) alternative to this
