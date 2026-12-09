# Write seekable animation as a pure function of time

Method · `method:write-seekable-animation-as-a-pure-function-of-time`

Every frame of code-drawn animation is computed from time alone: geometry and random values are prepared once, and draw(t) only positions, reveals and renders.

- Source: https://github.com/erhanmeydan/kilnframe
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

- part of [Kilnframe](../repo/erhanmeydan--kilnframe.md) (`repo:erhanmeydan/kilnframe`)
- uses [d3](../tool/d3.md) (`tool:d3`)
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`)
- uses [three](../tool/three.md) (`tool:three`)

## Linked from

- [Draw a scroll story as a pure function of scroll position](draw-a-scroll-story-as-a-pure-function-of-scroll-position.md) (`method:draw-a-scroll-story-as-a-pure-function-of-scroll-position`) alternative to this
- [Render a commercial launch film from deterministic Canvas and WebGL code with one style pack](render-a-commercial-film-from-deterministic-canvas-and-webgl-code.md) (`method:render-a-commercial-film-from-deterministic-canvas-and-webgl-code`) uses this
- [Kilnframe golden insert snapshots](../verifier/kilnframe-golden-insert-snapshots.md) (`verifier:kilnframe-golden-insert-snapshots`) verifies this
