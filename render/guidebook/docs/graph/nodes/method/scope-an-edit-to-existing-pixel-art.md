# Scope an edit to existing pixel art

Method · `method:scope-an-edit-to-existing-pixel-art`

Change someone's sprite without breaking what is right: read real layers and the ascii region first, state the plan, scope by selection, layer or region, and make the change in one labelled call.

- Source: https://github.com/with-pebbly/aseprite-ai-artist/blob/cd1bd2fa812b7bd2bdfb02c90462d986a33745f8/skills/fix/SKILL.md
- First published 2026-09-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/with-pebbly/aseprite-ai-artist)
- Also called: pixel art fix, safe edit, touch-up

## When to use

Edits, touch-ups or 'make it more X' on existing art.

## Decide

Never assume layer names or palette; ask before palette, canvas, merge or foreign-layer changes.

## Inputs

Existing sprite and the requested change.

## Method

Preflight, sprite info, preview, ascii of the region; one-line plan; restrict with selection, target layer or recolor region; one draw call with all ops and a label (one undo step); preview again.

## Expected artifact

Edited sprite with untouched regions identical.

## Check

Diff outside the scoped region is empty.

## Failure clue

Drawing into the wrong layer; a whole-cel recolor.

## Provenance

github.com/with-pebbly/aseprite-ai-artist skills/fix

## Links

- part of [Aseprite AI Artist](../repo/with-pebbly--aseprite-ai-artist.md) (`repo:with-pebbly/aseprite-ai-artist`): method:scope-an-edit-to-existing-pixel-art provenance names 'with pebbly aseprite ai artist'
