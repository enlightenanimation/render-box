# Source film media from the person's library before generating

Method · `method:source-film-media-from-own-library-before-generating`

Look for media in a fixed order: the person's own shot or paid material, then the free bundled library (music, sound effects, stickers), then paid generation, and bring everything into the project's assets folder.

- Source: https://github.com/openfilm/openfilm
- Also called: media sourcing, music search, sfx search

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

- part of [OpenFilm](../repo/openfilm--openfilm.md) (`repo:openfilm/openfilm`)
