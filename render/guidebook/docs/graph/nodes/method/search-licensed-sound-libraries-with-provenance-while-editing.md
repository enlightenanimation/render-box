# Search licensed sound libraries with provenance while editing

Method · `method:search-licensed-sound-libraries-with-provenance-while-editing`

FableCut searches Openverse for music and sound effects. It stores source and licence details for each imported track and lists credits for media used in an edit.

- Source: https://github.com/ronak-create/fablecut/blob/4b8570074cc90f46316016120f11b6cf2d157944/music.js
- Status: proposed
- First published 2026-07-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/ronak-create/FableCut)
- Also called: Openverse, SFX search, free sound effects
- 'sfx search' also names, in rank order: `method:source-film-media-from-own-library-before-generating`

## When to use

An edit needs whooshes, room tone or music and no generated or purchased audio is available.

## Decide

Check permitted use and attribution against the source for each cue. Hold items whose terms or permissions remain unclear.

## Inputs

Cue list with descriptions and durations.

## Method

Review the source page, creator and licence for each result. Keep that metadata attached to the chosen media and check the credits against the final edit.

## Expected artifact

Cue audio files plus a provenance manifest.

## Check

Every placed cue has a manifest row with an allowed licence; attribution text is generated for CC-BY.

## Failure clue

Cue sounds right but manifest shows unknown licence: replace it.

## Provenance

FableCut music.js uses the Openverse API for search and attribution. Cue review remains a proposed check.

## Links

- part of [FableCut](../repo/ronak-create--fablecut.md) (`repo:ronak-create/fablecut`): graph-locators.json: definition read in ronak-create/fablecut at 4b8570074cc90f46316016120f11b6cf2d157944, music.js
- uses [Openverse API](../project/openverse-api.md) (`project:openverse-api`): method:search-licensed-sound-libraries-with-provenance-while-editing provenance names 'openverse api'
