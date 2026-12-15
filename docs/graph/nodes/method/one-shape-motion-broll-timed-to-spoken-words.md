# One-shape motion B-roll timed to spoken words

Method · `method:one-shape-motion-broll-timed-to-spoken-words`

For a talking-head video, make cutaway clips where a single shape morphs size, corners and colour between states, driven by a cursor's clicks and drags, with each change landing on a transcript word.

- Source: https://github.com/barty-bart/motion-graphics/blob/3d83d987d658601d8a1269eb691622bdcd427335/skills/motion-broll/SKILL.md
- First published 2026-09-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/Barty-Bart/motion-graphics)
- Also called: animated cutaways, motion broll, talking head overlays, word-timed motion

## When to use

A creator wants motion graphics or B-roll for a talking-head video.

## Decide

One element that never cuts; content swaps with a short blur; timing comes from word timestamps.

## Inputs

Video, transcript with word times, brand look.

## Method

Pick moments from the transcript; plan each clip's states and the word each change hits; build clips with the motion engine; render frame by frame with motion blur; make contact sheets; deliver clips, a preview with them cut in, and before-after pages.

## Expected artifact

Clip files plus a preview render.

## Check

Each state change within a frame or two of its word.

## Failure clue

Cuts inside a clip, changes landing between words.

## Provenance

barty-bart/motion-graphics skills/motion-broll/SKILL.md

## Links

- part of [motion-graphics](../repo/barty-bart--motion-graphics.md) (`repo:barty-bart/motion-graphics`): method:one-shape-motion-broll-timed-to-spoken-words trigger names 'motion graphics'
