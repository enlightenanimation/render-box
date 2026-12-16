# Turn a video prompt into 3D blocking by ask, infer, omit

Method · `method:turn-a-video-prompt-into-3d-blocking-by-ask-infer-omit`

Read a pasted text-to-video prompt for six groups (aspect/duration, set, characters, focus props, per-shot camera, dialogue timing); ask only what the frame needs, infer stated defaults, omit what was never said; then place, read back and correct.

- Source: https://github.com/had0yun/cozyclay/blob/8a2ba1bd5f19e394abd826341904911d893c2e3c/docs/agent-prompt-to-scene.md
- First published 2026-07-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/HaD0Yun/CozyClay)
- Also called: Seedance prompt blocking, previz from prompt, prompt to previs

## When to use

A user wants a generated video shot blocked in 3D before generation.

## Decide

Ask: aspect, duration, relative placement of 2+ characters without direction, per-shot framing. Infer and list: heights, camera side, standing start, facing each other, FOV. Omit: unstated dialogue timing, walks, camera moves.

## Inputs

The video prompt.

## Method

Extract the six groups; batch the few questions; place set and cast; frame shots; read the scene back (describe/capture) and fix overlaps or floating figures; check camera side and the 180-degree rule across cuts by measurement.

## Expected artifact

Blocked scene and frames exported as reference for the video model.

## Check

No interpenetrating or floating characters on read-back; axis consistent across the cut.

## Failure clue

LLM-placed coordinates overlapping or hovering; invented camera moves.

## Provenance

had0yun/cozyclay docs/agent-prompt-to-scene.md

## Links

- alternative to [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`): browser clay previs driven from an existing video prompt
- part of [CozyClay](../repo/had0yun--cozyclay.md) (`repo:had0yun/cozyclay`): method:turn-a-video-prompt-into-3d-blocking-by-ask-infer-omit provenance names 'had0yun cozyclay'
