# Keep a performance loop range separate from its alternating direction

Method · `method:keep-a-performance-loop-range-separate-from-its-alternating-direction`

A gallery demonstration can begin and end on reserved source poses while alternating between them. Changing the direction setting alone still traverses the original range.

- Source: docs/methods-animation-motion.md#keep-a-performance-loop-range-separate-from-its-alternating-direction
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-animation-motion.md#keep-a-performance-loop-range-separate-from-its-alternating-direction)

## Decide

Define in and out points in source time. Apply the iteration direction separately and specify whether an edge frame is repeated by the delivery format.

## Expected artifact

The sampled anchor sequence is 1, 3, 1 and protected lead-in and tail labels never appear.

## Check

Render a 1–3 second section of a five-second labeled sequence for two alternating passes. Sample start, turnaround and final source time.

## Provenance

[Pinned upstream reference](https://github.com/theatre-js/theatre/blob/6ea82b938ea49609489f6377ded693ccc6ee8f5b/packages/core/src/sequences/TheatreSequence.ts#L32) · [Upstream terms](https://github.com/theatre-js/theatre/blob/6ea82b938ea49609489f6377ded693ccc6ee8f5b/packages/core/package.json#L4) · [Alternative notice](https://github.com/theatre-js/theatre/blob/6ea82b938ea49609489f6377ded693ccc6ee8f5b/README.md#L104) (Apache-2.0 for @theatre/core).
