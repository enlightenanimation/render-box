# Cross-kernel CAD boolean benchmark

Verifier · `verifier:cross-kernel-cad-boolean-benchmark`

Runs the same named CAD scenarios (primitives, transforms, regularized booleans, extrusion, mesh queries, STL/OBJ I/O, labyrinth and Sierpinski corpora) in csgrs, CGAL EPECK and OpenCascade, plus Manifold and boolmesh; one CSV schema, checksum stability and median ns ratios.

- Source: https://github.com/timschmidt/csgrs/blob/b2a80ce8558f4a7f1edf3bcfa07a2d9e03f1fc94/benchmarks/README.md
- Also called: cad kernel benchmark, cgal vs occt, mesh boolean benchmark

## Links

- part of [csgrs (Hyper geometry stack)](../repo/timschmidt--csgrs.md) (`repo:timschmidt/csgrs`): verifier:cross-kernel-cad-boolean-benchmark summary names 'csgrs'
- uses [CGAL](../tool/cgal.md) (`tool:cgal`): verifier:cross-kernel-cad-boolean-benchmark summary names 'cgal epeck'
- uses [Open CASCADE Technology](../tool/opencascade.md) (`tool:opencascade`): verifier:cross-kernel-cad-boolean-benchmark summary names 'opencascade'
- verifies [Admit an exact-geometry change only when the next operation can consume it](../method/admit-an-exact-geometry-change-only-when-the-next-operation-can-consume-it.md) (`method:admit-an-exact-geometry-change-only-when-the-next-operation-can-consume-it`): read in timschmidt/csgrs at b2a80ce8558f: .github/workflows/adversarial.yml, .github/workflows/coverage-lines.yml, .github/workflows/csgrs-ffi.yml and 7 more
