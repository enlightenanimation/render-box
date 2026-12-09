# Pixel compare of two live WebGL pages under a held frame loop

Verifier · `verifier:held-frame-loop-pixel-compare`

Both pages get the same held requestAnimationFrame clock and seeded random before their scripts run, load assets with no frames running, then step the same number of frames; the pictures are diffed and the run fails over a limit, with known regions reported apart.

- Source: https://github.com/playcanvas/react/blob/994d0b2f273c3ab814cc0df4604e7c734ed3d73b/packages/examples/scripts/compare.ts
- Also called: deterministic page capture, port parity check, visual diff

## Links

- alternative to [measure.visual](../op/measure.visual.md) (`op:measure.visual`): both diff a candidate render against a reference; this one makes two live pages deterministic first
- part of [playcanvas/react](../repo/playcanvas--react.md) (`repo:playcanvas/react`): verifier:held-frame-loop-pixel-compare locator names 'playcanvas react'
- uses [playcanvas](../tool/playcanvas.md) (`tool:playcanvas`): verifier:held-frame-loop-pixel-compare locator names 'playcanvas'
