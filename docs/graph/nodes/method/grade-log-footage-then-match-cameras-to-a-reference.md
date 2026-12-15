# Grade log footage to Rec.709, then match cameras to a reference

Method · `method:grade-log-footage-then-match-cameras-to-a-reference`

Convert log clips to Rec.709 first, then match every camera to the best-exposed main camera in order exposure/contrast, white balance, then shadows, highlights and saturation, one grade per camera, before any named look at moderate strength.

- Source: https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/color-match/SKILL.md
- First published 2026-08-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/iterative-computer/powermove)
- Also called: color match cameras, log to rec709, multicam grade, shot matching

## When to use

Footage from several cameras or log profiles must cut together, or a person asks for a look.

## Decide

Log first; reference = best-exposed main camera; ask for camera and picture profile when flat footage names no log curve instead of guessing.

## Inputs

Clips with their colour encoding; a clean frame per camera with a face and a neutral surface; optional LUT or look name.

## Method

Detect each clip encoding; bring log clips to Rec.709. Inspect a frame from each camera. Match others to the reference with small moves in order: exposure and contrast, white balance, then shadows, highlights, saturation; apply one grade to all clips of a camera. Apply a supplied LUT on an adjustment layer for a whole scene. For a named look start at strength 0.5-0.7 and judge on skin.

## Expected artifact

Clips that cut between cameras as one room with natural skin.

## Check

Compare skin and neutral patches across cameras (delta E) on matched frames; inspect skin after the look.

## Failure clue

Look applied before log conversion; per-clip grades drifting inside one camera.

## Provenance

https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/color-match/SKILL.md

## Links

- part of [Powermove](../repo/iterative-computer--powermove.md) (`repo:iterative-computer/powermove`): method:grade-log-footage-then-match-cameras-to-a-reference provenance names 'iterative computer powermove'
