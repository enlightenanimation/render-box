# Drawbench picture-to-CAD scorer

Verifier · `verifier:drawbench-picture-to-cad-scorer`

Bench of reference parts with drawings and ground truth that measures a built part itself: best of 24 orientations, minimum shared-volume overlap (0.98 drawing, 0.97 sketch, 0.90 photo), size, volume, hole matching and editable named parameters; deliberately wrong parts must fail. Cases split into development and held-out qualification sets.

- Source: https://github.com/MaxSikorski/jumpstart-3d/blob/a66184c42872a9c9b6d4c7831cbb654a5d05613e/test/drawbench/README.md
- Also called: cad overlap judge, drawbench, drawing to cad benchmark

## Links

- part of [JumpStart 3D](../repo/maxsikorski--jumpstart-3d.md) (`repo:maxsikorski/jumpstart-3d`): verifier:drawbench-picture-to-cad-scorer locator names 'maxsikorski jumpstart 3d'
- verifies [STEP (ISO 10303)](../format/step.md) (`format:step`): read in maxsikorski/jumpstart-3d at a66184c42872: test/drawbench/README.md names 'step'
- verifies [Drive browser CAD through MCP with checkpoints and spec checks](../method/drive-browser-cad-through-mcp-with-checkpoints-and-spec-checks.md) (`method:drive-browser-cad-through-mcp-with-checkpoints-and-spec-checks`): read in maxsikorski/jumpstart-3d at a66184c42872: test/drawbench/README.md, test/drawbench/bench.mjs, test/drawbench/cases.test.mjs and 7 more
