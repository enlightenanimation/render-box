# Photograph a clay set once in Blender and move its pieces on the page

Method · `method:photograph-a-clay-set-once-in-blender-and-move-its-pieces-on-the-page`

Render a clay tabletop headless in Blender as plates (set without movers) and sprites (movers with caught shadows), then move those pieces on the page's narration clock.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/references/core/clay.md
- First published 2026-10-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/DozenTwelve/Papermorph)
- Also called: 2.5d clay animation, blender plates and sprites, clay look

## When to use

A lesson or film benefits from tangible 3D-looking pictures but must stay a light, seekable web page.

## Decide

Render in Blender only once per set and pose; animate on the page, not in Blender.

## Inputs

A scene script using a shared prop library, Blender with Cycles.

## Method

1) Write a scene script from the kit. 2) Render draft then final plates and sprites headless. 3) Write a manifest the page loads. 4) Place and move pieces on the beat clock. 5) Check the pictures load, decode and fit in several browsers.

## Expected artifact

WebP plates and sprites with a manifest, used by a chapter page.

## Check

Clay check script passes in Chromium, Firefox and WebKit; frames show shadows staying under movers.

## Failure clue

Different Blender versions or GPU backends changing the look; sprites without caught shadows floating.

## Provenance

DozenTwelve/Papermorph references/core/clay.md, scripts/claykit.py, scripts/check_clay.py

## Links

- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`): method:photograph-a-clay-set-once-in-blender-and-move-its-pieces-on-the-page provenance names 'dozentwelve papermorph'
- requires [blender](../tool/blender.md) (`tool:blender`): method:photograph-a-clay-set-once-in-blender-and-move-its-pieces-on-the-page inputs names 'blender'
