# CAD example snapshots per export format

Verifier · `verifier:cad-example-snapshots-per-export-format`

Every example script is executed and its exported 3MF, OBJ and PLY bytes are snapshot-tested, alongside a parity test of the BOSL-style library against OpenSCAD output.

- Source: https://github.com/ad-si/luacad/blob/fdac2f7df7aef8c1100198ee3e4ca7ca95ae3fd7/crates/luacad/tests/bosl_vs_openscad.rs
- Also called: cad snapshot tests, export regression, openscad parity

## Links

- part of [LuaCAD](../repo/ad-si--luacad.md) (`repo:ad-si/luacad`): read in ad-si/luacad at fdac2f7df7ae: crates/luacad/tests/bosl_vs_openscad.rs, crates/luacad/tests/coverage.rs, crates/luacad/tests/example_snapshots.rs and 2 more
- uses [OpenSCAD](../tool/openscad.md) (`tool:openscad`): verifier:cad-example-snapshots-per-export-format summary names 'openscad'
- verifies [3MF](../format/3mf.md) (`format:3mf`): verifier:cad-example-snapshots-per-export-format summary names '3mf'
- verifies [Wavefront OBJ](../format/obj.md) (`format:obj`): verifier:cad-example-snapshots-per-export-format summary names 'obj'
- verifies [PLY](../format/ply.md) (`format:ply`): verifier:cad-example-snapshots-per-export-format summary names 'ply'
