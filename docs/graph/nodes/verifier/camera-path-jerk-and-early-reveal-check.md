# Camera path jerk and early-reveal check

Verifier · `verifier:camera-path-jerk-and-early-reveal-check`

Samples the page camera at 4x frame rate, computes on-screen speed, acceleration and jerk, and fails on velocity jumps outside declared shakes, a subject seen whole before its reveal time, or judged boxes leaving frame or entering the subtitle strip.

- Source: https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/styles/briefing-board/demo/tools/camcheck.mjs
- Also called: camcheck, camera smoothness, reveal guard

## Links

- part of [lemo-opuscar](../repo/lemomo-ai--lemo-opuscar.md) (`repo:lemomo-ai/lemo-opuscar`): read in lemomo-ai/lemo-opuscar at 439b98af08b0: styles/briefing-board/demo/tools/camcheck.mjs, styles/briefing-board/demo/tools/camplot.py, styles/briefing-board/demo/tools/cuecheck.py and 4 more
- verifies [Render a film as a deterministic page function of time](../method/render-a-film-as-a-deterministic-page-function-of-time.md) (`method:render-a-film-as-a-deterministic-page-function-of-time`): read in lemomo-ai/lemo-opuscar at 439b98af08b0: styles/briefing-board/demo/tools/camcheck.mjs, styles/briefing-board/demo/tools/camplot.py, styles/briefing-board/demo/tools/cuecheck.py and 4 more
