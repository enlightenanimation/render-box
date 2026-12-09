# Native CAD decode against its STEP export

Verifier · `verifier:native-cad-decode-vs-step-export-geometry-diff`

Decode a native CAD file and its STEP export, then compare measured bodies, faces and counts without relying on entity ids; disagreement beyond tolerance flags a wrong reading.

- Also called: CAD geometry diff, cadmpeg diff --geometry, measure native vs STEP

## Links

- part of [cadmpeg](../repo/cadmpeg--cadmpeg.md) (`repo:cadmpeg/cadmpeg`)
- verifies [STEP (ISO 10303)](../format/step.md) (`format:step`)
- verifies [Reverse-engineer a CAD format from one-edit save pairs](../method/reverse-engineer-a-cad-format-from-one-edit-save-pairs.md) (`method:reverse-engineer-a-cad-format-from-one-edit-save-pairs`)
