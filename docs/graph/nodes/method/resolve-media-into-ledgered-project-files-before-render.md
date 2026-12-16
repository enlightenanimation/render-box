# Resolve media into ledgered project files before render

Method · `method:resolve-media-into-ledgered-project-files-before-render`

Fetch or generate every music, sound, image, voice or footage asset at build time into the project with a ledger record of its source, so renders never touch the network.

- Source: https://github.com/heygen-com/hyperframes/blob/f2aa3c60e2860f37228a0c7b0405189e52304f60/skills/media-use/SKILL.md
- First published 2026-03-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/heygen-com/hyperframes)
- Also called: asset ledger, media resolve, offline render
- 'asset ledger' also names, in rank order: `method:pick-or-synthesize-game-sfx-within-one-sound-family-and-log-it`

## When to use

A video needs outside media (music, effects, icons, voice, stock or generated video).

## Decide

Reuse listed candidates first; generate only when nothing fits.

## Inputs

Intent per asset and its type.

## Method

Resolve each need with one command that prints the chosen id and local path; record source and metadata in the ledger; place and mix audio from local files; re-run only what changed.

## Expected artifact

Local asset files plus a ledger of sources.

## Check

Render works offline; every asset has a ledger record.

## Failure clue

Renders that call remote URLs; assets with no recorded source or licence.

## Provenance

heygen-com/hyperframes skills/media-use/SKILL.md, skills/figma/SKILL.md

## Links

- part of [HyperFrames](../repo/heygen-com--hyperframes.md) (`repo:heygen-com/hyperframes`): method:resolve-media-into-ledgered-project-files-before-render provenance names 'heygen com hyperframes'
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): method:resolve-media-into-ledgered-project-files-before-render provenance names 'hyperframes'
