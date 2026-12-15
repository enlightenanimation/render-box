# Make collage B-roll through metaphor, still and video gates

Method · `method:three-gate-collage-broll-metaphor-still-video`

Compress about five seconds of narration into one visual metaphor, approve it, generate one halftone paper-collage still, approve it, then animate first-to-last-frame assembly with a video model and QA it.

- Source: https://github.com/pyang5166/gbro-collage-broll/blob/a1a4ee2e2abf7d44e460026b706d0c72c2cf8a91/SKILL.md
- First published 2026-07-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/pyang5166/gbro-collage-broll)
- Also called: approval gated generation, collage b-roll, halftone paper collage
- 'collage b roll' also names, in rank order: `repo:pyang5166/gbro-collage-broll`

## When to use

A spoken line or abstract idea needs a short editorial collage B-roll shot.

## Decide

Spend generation money only after the metaphor and then the still are approved.

## Inputs

Narration line; image tool; video model key; ffmpeg.

## Method

1) Gate 1: meaning, mood, one-line visual proposition, three to six key objects, base and accent colour; no generation. 2) Gate 2: one final collage still. 3) Animate assembly from first and last frames; probe and QA the clip.

## Expected artifact

A short MP4 collage B-roll shot.

## Check

Each gate has an explicit approval; ffprobe confirms duration and format.

## Failure clue

Wrong metaphor discovered only after paying for video.

## Provenance

https://github.com/pyang5166/gbro-collage-broll (SKILL.md)

## Links

- part of [gbro-collage-broll](../repo/pyang5166--gbro-collage-broll.md) (`repo:pyang5166/gbro-collage-broll`): method:three-gate-collage-broll-metaphor-still-video trigger names 'collage b roll'
- uses [Gemini Omni](../model/gemini-omni.md) (`model:gemini-omni`): read in pyang5166/gbro-collage-broll at a1a4ee2e2abf: evals/evals.json names 'gemini omni'
