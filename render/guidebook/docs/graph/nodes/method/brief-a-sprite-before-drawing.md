# Brief a sprite before drawing

Method · `method:brief-a-sprite-before-drawing`

Turn an open pixel-art request into six fixed decisions (canvas size, palette, view, light direction, outline, destination), confirm once, then create the document with palette and layers before any pixel.

- Source: https://github.com/with-pebbly/aseprite-ai-artist/blob/cd1bd2fa812b7bd2bdfb02c90462d986a33745f8/skills/brief/SKILL.md
- First published 2026-09-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/with-pebbly/aseprite-ai-artist)
- Also called: new sprite document, pixel art planning, sprite brief

## When to use

A vague request such as 'make me a knight sprite'.

## Decide

Infer what the request implies, default the rest, ask once; set palette and layer structure before drawing because changing them later means repainting.

## Inputs

The request; any open sprite whose size and palette should be matched.

## Method

Read the existing document if any; fill size, palette, view, light, outline and destination from the request plus defaults (32x32, PICO-8, three-quarter, upper-left, selective dark outline); confirm in one message; create the canvas with headroom, RGB unless a hard palette is wanted, load the palette, build sketch/base/shading/outline layers or a rig in one batch.

## Expected artifact

A document with the agreed size, palette and named layers.

## Check

Document info shows the brief's size, palette entries and layers.

## Failure clue

Canvas resized mid-way; palette swapped after shading; drawing into the user's finished layer.

## Provenance

github.com/with-pebbly/aseprite-ai-artist skills/brief, skills/new

## Links

- part of [Aseprite AI Artist](../repo/with-pebbly--aseprite-ai-artist.md) (`repo:with-pebbly/aseprite-ai-artist`): method:brief-a-sprite-before-drawing provenance names 'with pebbly aseprite ai artist'
- uses [Aseprite](../tool/aseprite.md) (`tool:aseprite`): method:brief-a-sprite-before-drawing provenance names 'aseprite'
