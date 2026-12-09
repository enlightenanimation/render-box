# Turn reference looks into a code-drawable style preset

Method · `method:turn-reference-looks-into-a-code-drawable-style-preset`

Convert a described or referenced look into tokens, a style guide and a sound palette that code can actually render, and pick one style per video from its transcript.

- Source: https://github.com/erhanmeydan/kilnframe
- Also called: design tokens, look development, style preset

## When to use

An editor wants a custom visual style for all animated inserts of a video.

## Decide

Promise only what HTML, CSS, SVG, Canvas or Three.js can draw; read references for design language, not subjects.

## Inputs

Description and/or reference images; the video transcript for style choice.

## Method

Extract palette, contrast, shapes, line, texture, depth, type and motion; write tokens, a guide and sounds; when choosing among styles, match tone and needed techniques across the whole video.

## Expected artifact

Style preset files every later step reads.

## Check

Render a preview scene in the preset and compare against references.

## Failure clue

Presets describing looks code cannot reproduce (photographic texture, painterly strokes).

## Provenance

erhanmeydan/kilnframe prompts/style-create.md, suggest.md

## Links

- part of [Kilnframe](../repo/erhanmeydan--kilnframe.md) (`repo:erhanmeydan/kilnframe`)
