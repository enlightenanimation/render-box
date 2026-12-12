# Search licensed sound libraries with provenance while editing

Method · `method:search-licensed-sound-libraries-with-provenance-while-editing`

While an agent edits video, it searches open-licensed sound and music libraries by keyword, keeps only allowed licences and records the source and licence beside each cue.

- Source: known only from saved posts, which the public graph never names; no public page was found
- Status: proposed
- Also called: Openverse, SFX search, free sound effects
- 'sfx search' also names, in rank order: `method:source-film-media-from-own-library-before-generating`

## When to use

An edit needs whooshes, room tone or music and no generated or purchased audio is available.

## Decide

Pick CC0, CC-BY or public domain results; refuse non-commercial or unknown licences.

## Inputs

Cue list with descriptions and durations.

## Method

Query the open library API per cue; filter by licence; download; trim and loudness-match; write a provenance row with URL, author and licence.

## Expected artifact

Cue audio files plus a provenance manifest.

## Check

Every placed cue has a manifest row with an allowed licence; attribution text is generated for CC-BY.

## Failure clue

Cue sounds right but manifest shows unknown licence: replace it.

## Provenance

post:2111140116572049485 (Openverse API, Freesound, Jamendo)

## Links

- uses [Openverse API](../project/openverse-api.md) (`project:openverse-api`): method:search-licensed-sound-libraries-with-provenance-while-editing provenance names 'openverse api'
