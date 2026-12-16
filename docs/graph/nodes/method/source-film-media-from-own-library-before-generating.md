# Source film media from the person's library before generating

Method · `method:source-film-media-from-own-library-before-generating`

Look for media in a fixed order: the person's own shot or paid material, then the free bundled library (music, sound effects, stickers), then paid generation, and bring everything into the project's assets folder.

- Source: https://github.com/openfilm/openfilm/blob/c856eb855f1bf31e8184e32a2bbcd857985f645a/plugins/media/skills/media/SKILL.md
- First published 2026-10-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/openfilm/openfilm)
- Also called: media sourcing, music search, sfx search
- 'sfx search' also names, in rank order: `method:search-licensed-sound-libraries-with-provenance-while-editing`

## When to use

A film needs music, effects, footage, pictures or voice.

## Decide

Own material first, free library second, generation last.

## Inputs

Prompts describing the need; the project folder.

## Method

Search own media; search the library; only then generate; keep only assets the film uses.

## Expected artifact

Assets placed under the project and referenced by the timeline.

## Check

No generated asset where a library or own asset was available.

## Failure clue

Spending on generation for stock needs.

## Provenance

openfilm/openfilm plugins/media/skills/media/SKILL.md

## Links

- part of [OpenFilm](../repo/openfilm--openfilm.md) (`repo:openfilm/openfilm`): method:source-film-media-from-own-library-before-generating provenance names 'openfilm openfilm'
