# Paint each shot as a pure function of song time

Method · `method:paint-each-shot-as-a-pure-function-of-song-time`

For an offline-rendered music video whose frames render in parallel and out of order, every shot function paints the whole frame from time alone, with hashed per-object randomness and a time-reseeded jitter for hand-drawn boil.

- Source: https://github.com/JohnHeibel/PDoomVideo/blob/fa546a38092e75f2b079e6a86d6abc54dd525d17/ANIMATION_GUIDE.md
- First published 2026-09-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/JohnHeibel/PDoomVideo)
- Also called: hand-drawn boil, p5.brush, parallel frame rendering, pure frame function
- 'p5 brush' also names, in rank order: `tool:p5-brush`

## When to use

Code-drawn animation rendered frame by frame in parallel workers.

## Decide

No state carried between frames and no unseeded random calls.

## Inputs

Song timeline, storyboard shot list, drawing library.

## Method

Register each chapter with its start, end and a list of (cut time, shot function); call each shot as f(song time, time since shot start, shot length) and paint background included. Use a hash of an object index for stable randomness and a jitter reseeded a fixed number of times per second. Each author edits only their own chapter file and writes missing helpers privately.

## Expected artifact

Frames that are identical whenever re-rendered and can be rendered in any order.

## Check

Render a frame twice and in different order; pixels match.

## Failure clue

Flicker or objects jumping between renders from Math.random or carried state.

## Provenance

JohnHeibel/PDoomVideo ANIMATION_GUIDE.md @fa546a3

## Links

- part of [PDoomVideo](../repo/johnheibel--pdoomvideo.md) (`repo:johnheibel/pdoomvideo`): method:paint-each-shot-as-a-pure-function-of-song-time provenance names 'johnheibel pdoomvideo'
- uses [p5.brush](../tool/p5-brush.md) (`tool:p5-brush`): the method paints with p5.brush
