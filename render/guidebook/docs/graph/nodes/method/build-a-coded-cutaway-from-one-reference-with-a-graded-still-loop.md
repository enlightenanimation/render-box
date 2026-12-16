# Build a coded cutaway from one reference with a graded still loop

Method · `method:build-a-coded-cutaway-from-one-reference-with-a-graded-still-loop`

Rebuild a pictured machine or robotic creature in three.js code by first measuring the picture, writing a 10-12 line checklist, and grading side-by-side stills line by line before any filming; corrections become lines in a standing brief.

- Source: https://github.com/nyxera0x/cutaway/blob/5d8f1c6efe0ed65a8fc7647a7a2a3ee9fbb4d20a/SKILL.md
- First published 2026-11-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/Nyxera0x/cutaway)
- Also called: cutaway three.js, exploded view, reference matching loop
- 'exploded view' also names, in rank order: `skill:render-box-product-ad`, `skill:render-box-exploded-view-assembly-film`, `repo:elvarofficial/teardown`, `method:author-a-machine-cutaway-as-a-validated-parts-motion-spec`, `style:isometric-and-miniature/exploded-and-cutaway-view`, `paper:bang-generative-exploded-dynamics`
- 'reference matching loop' also names, in rank order: `method:fix-the-largest-reference-mismatch-first`

## When to use

An object or creature must be modelled in code to match one picture and then animated apart.

## Decide

Start from the picture, never imagination; stop after two still rounds for the person's approval; port the closest example film one to one and change only the body.

## Inputs

One reference image (or one generated from the prompt sheet).

## Method

Measure proportions as shares of body length and the dark-pixel share; write the checklist; build parts as named groups with anchors and a pose(state) function; render a still posed like the reference; stack reference, still and approved still; grade each line yes/partial/no; after approval give each part its own camera, render frames, add a scored soundtrack on the same timeline.

## Expected artifact

A self-contained HTML page and a 60 fps film with synced score.

## Check

Checklist lines all yes; measured proportions and dark share near the reference.

## Failure clue

Generic toy look from imagined detail; smooth bodies that read as toys.

## Provenance

cutaway SKILL.md and docs/

## Links

- part of [cutaway](../repo/nyxera0x--cutaway.md) (`repo:nyxera0x/cutaway`): method:build-a-coded-cutaway-from-one-reference-with-a-graded-still-loop provenance names 'cutaway'
- uses [three](../tool/three.md) (`tool:three`): method:build-a-coded-cutaway-from-one-reference-with-a-graded-still-loop summary names 'three'

## Linked from

- [Explain a machine as a validated parts, motion and tour specification](author-a-machine-cutaway-as-a-validated-parts-motion-spec.md) (`method:author-a-machine-cutaway-as-a-validated-parts-motion-spec`) alternative to this
- [Simulate a machine as one HTML page with solver-driven parts](simulate-a-machine-as-one-html-page-with-solver-driven-parts.md) (`method:simulate-a-machine-as-one-html-page-with-solver-driven-parts`) alternative to this
