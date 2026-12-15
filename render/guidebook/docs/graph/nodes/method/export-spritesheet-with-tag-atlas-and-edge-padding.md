# Export a spritesheet with tag atlas and edge padding

Method · `method:export-spritesheet-with-tag-atlas-and-edge-padding`

Choose export by consumer (Unity, Godot, web, preview, print), review first, then write a packed sheet split by tag with a JSON atlas and 1 px padding against bleed.

- Source: https://github.com/with-pebbly/aseprite-ai-artist/blob/cd1bd2fa812b7bd2bdfb02c90462d986a33745f8/skills/export/SKILL.md
- First published 2026-09-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/with-pebbly/aseprite-ai-artist)
- Also called: JSON atlas, spritesheet export, texture bleed

## When to use

Finished pixel art must leave the editor for an engine.

## Decide

Ask the target; tags named as the engine expects; reference and sketch layers hidden.

## Inputs

Reviewed, tagged sprite with frame durations.

## Method

Review; check tags, hidden reference layers, durations; export packed sheet by tag with padding 1 and atlas JSON; slices for 9-patch and pivots before export; GIF or 4-8x PNG for people.

## Expected artifact

PNG sheet plus JSON atlas with frame rects and tag ranges.

## Check

Atlas lists every tag; no neighbouring-frame line at non-integer zoom.

## Failure clue

Thin bleed line along sprite edges; untagged frames.

## Provenance

github.com/with-pebbly/aseprite-ai-artist skills/export

## Links

- part of [Aseprite AI Artist](../repo/with-pebbly--aseprite-ai-artist.md) (`repo:with-pebbly/aseprite-ai-artist`): method:export-spritesheet-with-tag-atlas-and-edge-padding provenance names 'with pebbly aseprite ai artist'
- uses [JSON](../format/json.md) (`format:json`): method:export-spritesheet-with-tag-atlas-and-edge-padding summary names 'json'
- uses [PNG](../format/png.md) (`format:png`): method:export-spritesheet-with-tag-atlas-and-edge-padding method names 'png'
- uses [Aseprite](../tool/aseprite.md) (`tool:aseprite`): method:export-spritesheet-with-tag-atlas-and-edge-padding provenance names 'aseprite'
