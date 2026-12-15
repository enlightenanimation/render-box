# Film a rigged model as shots of lossless passes

Method · `method:film-a-rigged-model-as-shots-of-lossless-passes`

Make a character film from a per-frame parameter timeline cut into shots, render each shot as lossless RGBA passes sharing one simulation, composite in code, iterate at quarter-frame half-scale preview and render final once.

- Source: https://github.com/hyperlogue/catchlight/blob/50715bc81a5dbc522b89a5015316e4d2d65b062c/skills/film-with-catchlight-model/SKILL.md
- First published 2026-09-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/hyperlogue/catchlight)
- Also called: ffv1 passes, preview then final, render passes, shot spec

## When to use

Producing a reel or demo video of an animated model with several framings.

## Decide

Iterate at preview quality; render final only after the cut is approved, with close-up stills checked at final scale first.

## Inputs

Model, timeline of params at film fps, shot specs, compositing code, audio.

## Method

Sample every param per frame, seeding randomness from stable ids. Define shots with framing and lead-in time so hair and cloth are moving at the cut. Validate specs against pixel and triangle budgets. Render passes as lossless video; give multiply-blended parts a white background pass. Composite frame by frame, encode, mux audio. Check frame counts and PSNR against the previous cut and look at every scene boundary.

## Expected artifact

A master film plus a smaller upload copy.

## Check

Cut checker: frame and duration counts, audio present, worst-PSNR frame against the previous cut explained.

## Failure clue

Multiply parts vanish on transparent black, a revision changes unrelated frames, a full disk truncates final passes.

## Provenance

hyperlogue/catchlight skills/film-with-catchlight-model/SKILL.md

## Links

- part of [Catchlight](../repo/hyperlogue--catchlight.md) (`repo:hyperlogue/catchlight`): method:film-a-rigged-model-as-shots-of-lossless-passes provenance names 'hyperlogue catchlight'
- uses [Catchlight model (.clm)](../format/clm.md) (`format:clm`): method:film-a-rigged-model-as-shots-of-lossless-passes provenance names 'catchlight model'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in hyperlogue/catchlight at 6f9173dd2b4f: skills/film-with-catchlight-model/SKILL.md names 'ffmpeg'
