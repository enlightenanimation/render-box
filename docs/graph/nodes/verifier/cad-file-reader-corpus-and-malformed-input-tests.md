# CAD file reader corpus and malformed-input tests

Verifier · `verifier:cad-file-reader-corpus-and-malformed-input-tests`

Each CAD format reader (DWG, DXF, f3d, IPT, RVT, IFC, FreeCAD, ZIP, CFB) is tested on a private real-file corpus located by an environment path and on crafted malformed inputs that must fail cleanly; third-party models are never committed.

- Source: https://github.com/mitcad/mitcad/blob/e89ae06000df3ca2cff7d09dabbdfcc754cc840f/core/dxf/tests/files/malformed.rs
- Licence: MIT
- Also called: corpus tests, format import tests, malformed file

## Links

- part of [MitCad](../repo/mitcad--mitcad.md) (`repo:mitcad/mitcad`)
- verifies [DXF](../format/dxf.md) (`format:dxf`)
- verifies [IFC](../format/ifc.md) (`format:ifc`)
