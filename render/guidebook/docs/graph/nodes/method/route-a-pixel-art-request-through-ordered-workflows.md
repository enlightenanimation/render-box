# Route a pixel-art request through ordered workflows

Method · `method:route-a-pixel-art-request-through-ordered-workflows`

Front-door procedure: decide live window or headless batch editor first, check readiness, then run brief, concept, new, draw, shade, rig, animate, review and export in the cheap-mistakes order, reading each workflow rather than recalling it.

- Source: https://github.com/with-pebbly/aseprite-ai-artist/blob/cd1bd2fa812b7bd2bdfb02c90462d986a33745f8/CHANGELOG.md
- First published 2026-09-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/with-pebbly/aseprite-ai-artist)
- Also called: aseprite -b, headless aseprite, pixel art studio

## When to use

A request spanning several steps, e.g. an animated character for an engine.

## Decide

Live when the user watches and can undo; headless when only files and previews matter; never edit files on disk as a fallback.

## Inputs

Request, target engine.

## Method

Pick mode and preflight; plan the workflow chain; hand parts to specialist agents where available; show previews as you go; review before declaring done; save explicitly in headless.

## Expected artifact

Finished, reviewed and exported asset set.

## Check

Review report with evidence; files saved.

## Failure clue

Unreviewed results declared done; file-level edits bypassing the editor.

## Provenance

github.com/with-pebbly/aseprite-ai-artist skills/studio, AGENTS.md (headless runner around the same Lua extension)

## Links

- part of [Aseprite AI Artist](../repo/with-pebbly--aseprite-ai-artist.md) (`repo:with-pebbly/aseprite-ai-artist`): method:route-a-pixel-art-request-through-ordered-workflows provenance names 'with pebbly aseprite ai artist'
- uses [Aseprite](../tool/aseprite.md) (`tool:aseprite`): method:route-a-pixel-art-request-through-ordered-workflows provenance names 'aseprite'
