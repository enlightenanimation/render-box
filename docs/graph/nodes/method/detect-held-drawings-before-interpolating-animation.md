# Detect held drawings before interpolating animation

Method · `method:detect-held-drawings-before-interpolating-animation`

Before frame interpolation of animation shot on twos or threes, detect repeated drawings and interpolate only between real pose changes so holds are not smeared.

## When to use

Raising the frame rate of hand-drawn or anime footage.

## Decide

Interpolate across distinct drawings, keep held frames held.

## Inputs

Video, frame difference threshold.

## Method

Mark frames nearly identical to the previous as holds; group runs; interpolate between run boundaries with timing that respects the original cadence.

## Expected artifact

Higher-frame-rate clip without ghosting on holds.

## Check

Held stretches stay static; motion between drawings is smooth.

## Failure clue

Wobble or blend ghosts during holds; threshold catching slow camera pans as holds.

## Provenance

repo:monzikwastaken/framegen; post:2126586901322928497

## Links

- uses [video.interpolate](../op/video.interpolate.md) (`op:video.interpolate`)
- uses [Framegen](../repo/monzikwastaken--framegen.md) (`repo:monzikwastaken/framegen`)
