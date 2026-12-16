# Track mattes from VLM-named objects with SAM3

Method · `method:track-mattes-from-vlm-named-objects-with-sam3`

Ask a vision-language model to name the objects in a frame as short words, feed each word to SAM3 detection and video tracking, and output one matte per object.

- Source: https://github.com/ainvfx/ainvfx-paintaplate/blob/63eb2b2484a2412bdbcb10656e3b52c2fe7ef500/web/workflows/matte.json
- First published 2026-10-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/AInVFX/ainvfx-paintaplate)
- Also called: SAM3 video track, text-prompted matte

## When to use

A plate needs mattes for several objects and nobody listed them.

## Decide

Let a VLM propose object words, then segment by text.

## Inputs

Plate frames, VLM, SAM3 checkpoint.

## Method

Take a frame; generate object words; for each, encode text and run SAM3 detect on stills or video track over frames; write masks.

## Expected artifact

Per-object matte sequences.

## Check

Overlay mattes on frames; check each word matched the intended object.

## Failure clue

Synonym words matching the wrong object; tracks lost after occlusion.

## Provenance

ainvfx/ainvfx-paintaplate web/workflows/matte.json, snap.json

## Links

- alternative to [video.segment](../op/video.segment.md) (`op:video.segment`): words come from a VLM pass instead of the user
- part of [ainvfx-paintaplate](../repo/ainvfx--ainvfx-paintaplate.md) (`repo:ainvfx/ainvfx-paintaplate`): method:track-mattes-from-vlm-named-objects-with-sam3 provenance names 'ainvfx ainvfx paintaplate'
