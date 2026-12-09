# Pixel compare of two live WebGL pages under a held frame loop

Verifier · `verifier:held-frame-loop-pixel-compare`

Both pages get the same held requestAnimationFrame clock and seeded random before their scripts run, load assets with no frames running, then step the same number of frames; the pictures are diffed and the run fails over a limit, with known regions reported apart.

- Source: https://github.com/playcanvas/react/tree/main/packages/examples/scripts
- Also called: deterministic page capture, port parity check, visual diff

## Links

- alternative to [measure.visual](../op/measure.visual.md) (`op:measure.visual`): both diff a candidate render against a reference; this one makes two live pages deterministic first
- part of [playcanvas/react](../repo/playcanvas--react.md) (`repo:playcanvas/react`)
- requires [playcanvas](../tool/playcanvas.md) (`tool:playcanvas`)
