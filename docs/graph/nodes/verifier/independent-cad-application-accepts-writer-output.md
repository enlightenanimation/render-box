# Independent CAD application accepts writer output

Verifier · `verifier:independent-cad-application-accepts-writer-output`

A scheduled lane feeds every file a writer produces into a separate native application (FreeCAD for IGES) and asserts it imports, keeping round-trip claims backed by an outside reader.

- Source: https://github.com/cadmpeg/cadmpeg/blob/691731eca5c2705ba6776b004e5ef39692469cff/.github/workflows/interop.yml
- Also called: FreeCAD import check, interop lane, round-trip acceptance

## Links

- part of [cadmpeg](../repo/cadmpeg--cadmpeg.md) (`repo:cadmpeg/cadmpeg`): read in cadmpeg/cadmpeg at 691731eca5c2: .github/workflows/audit.yml, .github/workflows/ci.yml, .github/workflows/codeql.yml and 7 more
- uses [FreeCAD](../tool/freecad.md) (`tool:freecad`): verifier:independent-cad-application-accepts-writer-output summary names 'freecad'
- verifies [STEP (ISO 10303)](../format/step.md) (`format:step`): read in cadmpeg/cadmpeg at 691731eca5c2: .github/workflows/ci.yml names 'step'
