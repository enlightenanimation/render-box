# Independent CAD application accepts writer output

Verifier · `verifier:independent-cad-application-accepts-writer-output`

A scheduled lane feeds every file a writer produces into a separate native application (FreeCAD for IGES) and asserts it imports, keeping round-trip claims backed by an outside reader.

- Also called: FreeCAD import check, interop lane, round-trip acceptance

## Links

- part of [cadmpeg](../repo/cadmpeg--cadmpeg.md) (`repo:cadmpeg/cadmpeg`)
- uses [FreeCAD](../tool/freecad.md) (`tool:freecad`)
- verifies [STEP (ISO 10303)](../format/step.md) (`format:step`)
