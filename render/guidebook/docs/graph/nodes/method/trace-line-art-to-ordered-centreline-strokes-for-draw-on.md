# Trace line art into ordered centreline strokes for a draw-on animation

Method · `method:trace-line-art-to-ordered-centreline-strokes-for-draw-on`

Skeletonise dark lines on light paper into centreline polylines, drop short fragments, and order the strokes the way a hand would draw them, so an SVG path animation reveals the drawing stroke by stroke.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/scripts/trace.py
- First published 2026-10-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/DozenTwelve/Papermorph)
- Also called: draw-on animation, line drawing reveal, skeletonize to svg strokes

## When to use

A found or generated line drawing should appear to draw itself on screen.

## Decide

Use centrelines, not outlines, so each stroke reveals as a single line.

## Inputs

A line-art image.

## Method

Threshold, skeletonise, trace connected paths to polylines, filter by minimum length, sort into a hand-like order (top-left to bottom-right, long strokes first within a region), write SVG or a stroke list for the page.

## Expected artifact

An SVG of ordered strokes.

## Check

Revealed strokes reproduce the drawing without double lines.

## Failure clue

Outline tracing producing doubled strokes; random stroke order reading as noise.

## Provenance

DozenTwelve/Papermorph scripts/trace.py

## Links

- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`): method:trace-line-art-to-ordered-centreline-strokes-for-draw-on provenance names 'dozentwelve papermorph'
- uses [SVG](../format/svg.md) (`format:svg`): method:trace-line-art-to-ordered-centreline-strokes-for-draw-on summary names 'svg'
