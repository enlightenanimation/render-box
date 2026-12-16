# Paint what stays still with an image model; draw what moves in code

Method · `method:paint-what-stays-still-and-code-what-moves`

Ask one question per element, does it move: static sets and rigid props are painted by an image model (keyed off a magenta ground), anything jointed or deforming is drawn in code.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/references/picture-books/painting.md
- First published 2026-10-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/DozenTwelve/Papermorph)
- Also called: hybrid generated and coded animation, image model for backgrounds, magenta key cutout, painted sets

## When to use

Mixing generated imagery with code animation without the generated parts needing to move.

## Decide

Generate only static or rigidly-moving parts; never ask the image model for anything that must deform.

## Inputs

Set descriptions, the puppet look, an image model and a cost ledger.

## Method

1) Paint one set two or three ways at the lowest quality, composite puppets, let the user choose. 2) Paint the rest in that look. 3) Generate props on magenta and key them to transparent pieces. 4) Replace the SVG set sketch by painted layers from a manifest. 5) Log each paid picture to a cost ledger.

## Expected artifact

Painted set layers and transparent props placed by a manifest.

## Check

Composited frames read as one style; puppets and painted props share lighting and scale.

## Failure clue

Asking the model for jointed characters; style mismatch between painted sets and code puppets.

## Provenance

DozenTwelve/Papermorph references/picture-books/painting.md, scripts/painted.py, scripts/cutout.py, scripts/ledger.py

## Links

- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`): method:paint-what-stays-still-and-code-what-moves provenance names 'dozentwelve papermorph'
