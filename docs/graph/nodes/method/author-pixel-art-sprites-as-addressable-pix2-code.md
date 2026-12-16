# Author pixel-art sprites as addressable PIX2 code

Method · `method:author-pixel-art-sprites-as-addressable-pix2-code`

Have a model write sprites as deterministic text: metadata, grid, named palette, cells of explicit integer pixel records (absent means transparent) and animations listing frames, then edit by surgical pixel operations instead of regenerating.

- Source: https://github.com/dotlinux26/noiradix-studio/blob/18d93881db58cce6eb0a636539cb8caff3ecdd26/docs/PIX2/PIX2_AI_AUTHORING_GUIDE.md
- First published 2026-11-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/dotlinux26/noiradix-studio)
- Also called: pix2, pixel art for llm, sprite as code
- 'pix2' also names, in rank order: `format:pix2`

## When to use

A language model must create or edit small sprites and animation frames exactly.

## Decide

Write code, never an image; top-left origin; only drawn pixels exist; edit only addressed pixels.

## Inputs

Sprite size, palette, directions and frames wanted.

## Method

Declare palette names; write cells pixel by pixel with comments per part; define animations with fps and loop; for edits set, erase or replace specific coordinates; validate and load in the editor.

## Expected artifact

A .pix2 file that loads, exports to a sprite sheet and reloads unchanged.

## Check

Validator passes; load, edit, undo, export and reload round trip keeps the pixels.

## Failure clue

Coordinates outside the cell, or a full rewrite that changes untouched pixels.

## Provenance

https://github.com/dotlinux26/noiradix-studio docs/PIX2/PIX2_AI_AUTHORING_GUIDE.md

## Links

- part of [NOIRADIX Studio](../repo/dotlinux26--noiradix-studio.md) (`repo:dotlinux26/noiradix-studio`): method:author-pixel-art-sprites-as-addressable-pix2-code provenance names 'dotlinux26 noiradix studio'
- uses [PIX2 sprite text](../format/pix2.md) (`format:pix2`): method:author-pixel-art-sprites-as-addressable-pix2-code expected_artifact names 'pix2'
