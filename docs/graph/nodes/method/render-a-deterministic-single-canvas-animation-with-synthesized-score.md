# Render a deterministic single-canvas animation with a synthesized score

Method · `method:render-a-deterministic-single-canvas-animation-with-synthesized-score`

Make a short explainer or story as one canvas drawn and scored procedurally, deterministic per frame, from an approved storyboard and a pluggable style kit, rendered by a headless browser and ffmpeg, with word-timed voice-over.

- Source: https://github.com/cth9191/animate/blob/7e5eb56feb2dd573f890e1b7b34748af43d58263/README.md
- First published 2026-10-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/cth9191/animate)
- Also called: code animation explainer, procedural canvas animation

## When to use

A short animated explainer or story is wanted in a chosen look without a 3D or video model.

## Decide

Approve story and look before animating; pick or derive a style kit from references.

## Inputs

Brief, optional voice-over, a style kit (scenes, bridges, score).

## Method

Check tools; write the brief; storyboard and get approval; look at the style sample; build scenes, transitions and procedural score; time words with a transcriber; check each key frame against the frame grammar and the style checklist; render frames headless and encode.

## Expected artifact

An MP4 and the piece source.

## Check

Key frames pass the frame checklist; render is identical across runs.

## Failure clue

Animation built before the storyboard was approved, forcing a full rebuild.

## Provenance

plugins/animate/skills/animate/SKILL.md ; styles/*/demo/

## Links

- part of [animate](../repo/cth9191--animate.md) (`repo:cth9191/animate`): method:render-a-deterministic-single-canvas-animation-with-synthesized-score provenance names 'animate skill'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:render-a-deterministic-single-canvas-animation-with-synthesized-score summary names 'ffmpeg'
