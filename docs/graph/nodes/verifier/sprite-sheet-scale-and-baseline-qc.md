# Sprite sheet scale and baseline QC

Verifier · `verifier:sprite-sheet-scale-and-baseline-qc`

Split an image-model sprite sheet on a flat key colour into equal cells and fail closed unless body-scale variation and feet-anchor deviation stay under thresholds; a failure means a new sheet, never hand-patched frames.

- Source: https://github.com/rlaope/oh-my-hermes/blob/e81ff2fc33afcd0282de64d82258d94419424f71/.claude/agent-skills/omh-sprite-forge/references/procedure.md
- Also called: anchor deviation, body scale CV, sprite sheet QC, sprite-forge
- 'sprite forge' also names, in rank order: `repo:0x0funky/agent-sprite-forge`

## Links

- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`): read in rlaope/oh-my-hermes at e81ff2fc33af: .claude/agent-skills/omh-sprite-forge/references/procedure.md
- uses [pillow](../tool/pillow.md) (`tool:pillow`): read in rlaope/oh-my-hermes at e81ff2fc33af: .claude/agent-skills/omh-sprite-forge/references/procedure.md names 'pillow'
