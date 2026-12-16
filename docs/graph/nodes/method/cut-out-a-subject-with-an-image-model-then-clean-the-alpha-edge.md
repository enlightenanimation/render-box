# Cut out a subject with an image model, then clean the alpha edge

Method · `method:cut-out-a-subject-with-an-image-model-then-clean-the-alpha-edge`

Two separate image-model edit passes: first extract the exact subject onto transparency without regenerating it, then a second pass only removes fringe and halo pixels.

- Source: https://github.com/remotion-dev/remotion/blob/890e728285d75657a411bc45994958a0026c0dd4/packages/brand/public/iterate-fast-portraits/processing-prompts.txt
- First published 2020-06-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/remotion-dev/remotion)
- Also called: alpha matte cleanup, background removal, thumbnail cutout, transparent portrait
- 'background removal' also names, in rank order: `op:image.remove_background`

## When to use

You need a transparent cutout of a real person or object from a video still, keeping identity exact.

## Decide

Split extraction and edge cleanup into two calls; never ask one pass to both cut and retouch.

## Inputs

The exact source still; crop intent.

## Method

Pass 1: name the use as background extraction, list everything to remove, list identity features that must stay unchanged, forbid retouching and added outlines, set the crop to avoid reconstructing hidden parts, demand real RGBA. Pass 2: on the cutout, remove stray chunks and coloured fringe only, edge colours from adjacent subject, same size and framing.

## Expected artifact

An RGBA PNG with opaque interior and clean anti-aliased edge.

## Check

Composite on dark and light backgrounds; zoom edges for halos; compare face against the still.

## Failure clue

Checkerboard baked into pixels; red or white halos; a regenerated face.

## Provenance

remotion-dev/remotion packages/brand/public/iterate-fast-portraits/processing-prompts.txt

## Links

- part of [Remotion](../repo/remotion-dev--remotion.md) (`repo:remotion-dev/remotion`): method:cut-out-a-subject-with-an-image-model-then-clean-the-alpha-edge provenance names 'remotion dev remotion'
- uses [PNG](../format/png.md) (`format:png`): method:cut-out-a-subject-with-an-image-model-then-clean-the-alpha-edge expected_artifact names 'png'
