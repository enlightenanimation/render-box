# Camera path jerk and early-reveal check

Verifier · `verifier:camera-path-jerk-and-early-reveal-check`

Samples the page camera at 4x frame rate, computes on-screen speed, acceleration and jerk, and fails on velocity jumps outside declared shakes, a subject seen whole before its reveal time, or judged boxes leaving frame or entering the subtitle strip.

- Also called: camcheck, camera smoothness, reveal guard

## Links

- part of [lemo-opuscar](../repo/lemomo-ai--lemo-opuscar.md) (`repo:lemomo-ai/lemo-opuscar`)
- verifies [Render a film as a deterministic page function of time](../method/render-a-film-as-a-deterministic-page-function-of-time.md) (`method:render-a-film-as-a-deterministic-page-function-of-time`)
