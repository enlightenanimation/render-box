# Native CAD decode against its STEP export

Verifier · `verifier:native-cad-decode-vs-step-export-geometry-diff`

Decode a native CAD file and its STEP export, then compare measured bodies, faces and counts without relying on entity ids; disagreement beyond tolerance flags a wrong reading.

- Source: https://github.com/cadmpeg/cadmpeg/blob/691731eca5c2705ba6776b004e5ef39692469cff/docs/cadir-v11.md
- Also called: CAD geometry diff, cadmpeg diff --geometry, measure native vs STEP

## Links

- part of [cadmpeg](../repo/cadmpeg--cadmpeg.md) (`repo:cadmpeg/cadmpeg`): read in cadmpeg/cadmpeg at 691731eca5c2: docs/admissibility-routes.md, docs/architecture.md, docs/cad-ir.md and 7 more
- verifies [STEP (ISO 10303)](../format/step.md) (`format:step`): verifier:native-cad-decode-vs-step-export-geometry-diff summary names 'step'
- verifies [Reverse-engineer a CAD format from one-edit save pairs](../method/reverse-engineer-a-cad-format-from-one-edit-save-pairs.md) (`method:reverse-engineer-a-cad-format-from-one-edit-save-pairs`): read in cadmpeg/cadmpeg at 691731eca5c2: docs/admissibility-routes.md, docs/architecture.md, docs/cad-ir.md and 7 more
