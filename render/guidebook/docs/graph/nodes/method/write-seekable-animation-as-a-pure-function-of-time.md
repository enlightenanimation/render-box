# Write seekable animation as a pure function of time

Method · `method:write-seekable-animation-as-a-pure-function-of-time`

Every frame of code-drawn animation is computed from time alone: geometry and random values are prepared once, and draw(t) only positions, reveals and renders.

- Source: https://github.com/erhanmeydan/kilnframe/blob/73678b69a24b003370a42dbbd9953d5814d20064/packages/core/prompts/compose.md
- First published 2026-10-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/erhanmeydan/kilnframe)
- Also called: deterministic frames, frame-pure, renderFrame(t), seekable animation

## When to use

Animation code will be rendered frame by frame, in any order, by a headless browser.

## Decide

No per-frame randomness or state integration; seeded generators at build time; tweens via setters so any frame can be seeked.

## Inputs

Scene plan, style tokens, word timings.

## Method

Build strokes, particles, geometry and materials once; in draw(t) compute each element from t (stroke length reached, p0 + v*t, tween value); reveal text by word times; never create objects per frame.

## Expected artifact

An HTML scene that renders the same pixels for the same t regardless of render order.

## Check

Render frames out of order and in order and compare hashes; seek to arbitrary t.

## Failure clue

Particles integrated over previous frames; geometry allocated in the frame loop; Math.random per frame.

## Provenance

erhanmeydan/kilnframe packages/core/prompts/techniques/*.md and compose.md

## Links

- part of [Kilnframe](../repo/erhanmeydan--kilnframe.md) (`repo:erhanmeydan/kilnframe`): method:write-seekable-animation-as-a-pure-function-of-time provenance names 'erhanmeydan kilnframe'
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): read in erhanmeydan/kilnframe at 73678b69a24b: examples/techniques/data-viz/README.md names 'hyperframes'
- uses [three](../tool/three.md) (`tool:three`): read in erhanmeydan/kilnframe at 73678b69a24b: examples/techniques/three-3d/kil-surec/README.md names 'three'

## Linked from

- [Kilnframe golden insert snapshots](../verifier/kilnframe-golden-insert-snapshots.md) (`verifier:kilnframe-golden-insert-snapshots`) verifies this
