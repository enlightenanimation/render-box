# FLIP score of renders against Blender Cycles reference scenes

Verifier · `verifier:flip-score-renders-against-blender-cycles-reference-scenes`

Fixed scene suite rendered by the engine and by Blender Cycles (and EEVEE); NVIDIA FLIP mean error per scene stored as a baseline, with a 0.01 FLIP regression margin for baked lighting and tier matrices at equal sample counts.

- Source: https://github.com/codepawl/crucible/blob/182149234edad5b8a123f7a87917ce2d8ef95cbd/bench/reference/README.md
- Also called: cycles parity, flip metric, reference render score, renderer parity benchmark

## Links

- part of [67.js](../repo/codepawl--67.js.md) (`repo:codepawl/67.js`): read in codepawl/67.js at 182149234eda: .claude/rules/look.md
- uses [blender](../tool/blender.md) (`tool:blender`): verifier:flip-score-renders-against-blender-cycles-reference-scenes summary names 'blender'
