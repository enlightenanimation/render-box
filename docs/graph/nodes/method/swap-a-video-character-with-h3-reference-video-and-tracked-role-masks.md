# Swap a video character with H3 reference video and tracked role masks

Method · `method:swap-a-video-character-with-h3-reference-video-and-tracked-role-masks`

Replace a person or object in a video while keeping camera, cuts, motion and sound: track people with SAM 3, mask roles, describe shots with a VLM, and regenerate masked segments with MiniMax H3 reference-to-video in chained segments.

- Source: https://github.com/D3voz/openjutsu
- Also called: character swap video, genjutsu, motion transfer, object swap

## When to use

You need a video with a different character, outfit or object, same performance.

## Decide

Simple mode for the main person; advanced mode to map several people to photos; a separate face pass for small faces.

## Inputs

Source video, character or object photo, local GPU with open weights.

## Method

Load video; track people and pick roles; build grey-mannequin masks and grow them; slice source into shots; describe each shot with the VLM; run the chained H3 segment loop with masked targets; review and assemble segments with original audio; optional face crop-redraw-stitch and colour pass.

## Expected artifact

A swapped video with original timing and audio.

## Check

Per-segment review node; fit check of the added object; watch cut boundaries.

## Failure clue

Mask too tight leaves source edges; drift across segment joins; tiny faces lose identity without the face pass.

## Provenance

D3voz/openjutsu workflows/*.api.json, README.md

## Links

- part of [Openjutsu](../repo/d3voz--openjutsu.md) (`repo:d3voz/openjutsu`)
- requires [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`)
- requires [ComfyUI](../tool/comfyui.md) (`tool:comfyui`)
- uses [MP4](../format/mp4.md) (`format:mp4`)
