# Render examples against checked-in screenshot baselines

Verifier · `verifier:render-examples-against-checked-in-screenshot-baselines`

Load each example headless with deterministic injection (fixed time, seeded random, no animation frame drift), capture a screenshot and compare it with the stored baseline image within a pixel tolerance; a coverage check makes sure every example has a baseline.

- Source: https://github.com/mrdoob/three.js/tree/8407ba10221c0d78b7bfe3b76e93334447bd4dd0/test/e2e
- Also called: example screenshots, screenshot regression, visual regression test

## Links

- part of [Three.js](../repo/mrdoob--three.js.md) (`repo:mrdoob/three.js`)
- part of [Pts](../repo/williamngan--pts.md) (`repo:williamngan/pts`)
- requires [three](../tool/three.md) (`tool:three`)
- verifies [PNG](../format/png.md) (`format:png`)
