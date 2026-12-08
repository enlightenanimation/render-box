# Sprite sheet scale and baseline QC

Verifier · `verifier:sprite-sheet-scale-and-baseline-qc`

Split an image-model sprite sheet on a flat key colour into equal cells and fail closed unless body-scale variation and feet-anchor deviation stay under thresholds; a failure means a new sheet, never hand-patched frames.

- Also called: anchor deviation, body scale CV, sprite sheet QC, sprite-forge

## Links

- alternative to [Agent Sprite Forge](../repo/0x0funky--agent-sprite-forge.md) (`repo:0x0funky/agent-sprite-forge`): numeric fail-closed thresholds instead of per-clip keying
- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`)
- requires [pillow](../tool/pillow.md) (`tool:pillow`)
- verifies [PNG](../format/png.md) (`format:png`)

## Linked from

- [Generate then review a sprite sheet against a grid checklist](../method/generate-then-review-a-sprite-sheet-against-a-grid-checklist.md) (`method:generate-then-review-a-sprite-sheet-against-a-grid-checklist`) alternative to this
